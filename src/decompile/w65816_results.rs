//! Values a 65816 function leaves for its caller outside A.
//!
//! The pipeline observes A at a return. A 65816 routine written by hand
//! returns where its author liked, often a yes or no in the carry flag, and
//! `CallConvention::W65816` assumes that the direct page and the data bank
//! come back unchanged. This pass reads the lifted IR before construction
//! and finds, for each `rts` or `rtl`, what reaches it: X, Y, the direct
//! page and the data bank where an instruction of the function wrote them,
//! and the carry where `clc` or `sec` set it last on some path. The builder
//! observes those at the return (`RetLoc::Left`), the text names each after
//! the return statement, and the function is partial with a reason that says
//! so ([`settle`]).
//!
//! What does not count:
//!
//! - a register pulled from the stack bytes that hold its entry value
//!   (`phx` ... `plx`, `phb` ... `plb`). The bytes the function pushed are
//!   followed by position. A call is assumed to leave them alone, and so is
//!   a store through a pointer; after a write of the stack pointer nothing
//!   is known, and a register is named when it need not be;
//! - the high byte of X or Y alone, which every change to 8-bit index
//!   registers clears;
//! - what a call left there: the call's own convention speaks for it;
//! - the other flags, and a carry that arithmetic or a compare left. It may
//!   be a result all the same.

use std::collections::BTreeMap;

use super::hir::{Function, IssueKind, RetLoc, Terminator};
use crate::ir::{Effect, FunctionIr, InstructionIr, Location, Value};
use crate::ssa::{Variable, effect_variables};
use crate::w65816::{Insn, Mapping, Mode, X};
use crate::w65816_ir::{A, CARRY, D, DB, INDEX_X, INDEX_Y};

/// The followed registers, two bytes each (the data bank has one).
const REGISTERS: [&str; 5] = [A, INDEX_X, INDEX_Y, D, DB];
const BYTES: [usize; 5] = [2, 2, 2, 2, 1];

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Byte {
    /// This byte of the entry value of the register with this index.
    Entry(u8, u8),
    /// What a call or an unmodelled instruction left.
    Left,
    Written,
}

impl Byte {
    fn join(self, other: Self) -> Self {
        if self == other {
            self
        } else {
            // Two entry bytes that differ: something moved one there.
            self.max(other).max(Self::Left)
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
struct State {
    registers: [[Byte; 2]; 5],
    /// The bytes pushed since entry, the last one on top.
    stack: Option<Vec<Byte>>,
    /// `clc` or `sec` may have set the carry last.
    carry: bool,
}

impl State {
    fn entry() -> Self {
        let mut registers = [[Byte::Written; 2]; 5];
        for (index, bytes) in registers.iter_mut().enumerate() {
            *bytes = [Byte::Entry(index as u8, 0), Byte::Entry(index as u8, 1)];
        }
        Self {
            registers,
            stack: Some(Vec::new()),
            carry: false,
        }
    }

    /// Join `other` into `self`; whether it changed.
    fn join(&mut self, other: &Self) -> bool {
        let old = self.clone();
        for (bytes, others) in self.registers.iter_mut().zip(&other.registers) {
            for (byte, other) in bytes.iter_mut().zip(others) {
                *byte = byte.join(*other);
            }
        }
        self.stack = match (self.stack.take(), &other.stack) {
            (Some(mut stack), Some(others)) if stack.len() == others.len() => {
                for (byte, other) in stack.iter_mut().zip(others) {
                    *byte = byte.join(*other);
                }
                Some(stack)
            }
            _ => None,
        };
        self.carry |= other.carry;
        *self != old
    }

    fn push(&mut self, bytes: &[Byte]) {
        const MAX_PUSHED: usize = 4096;
        if let Some(stack) = &mut self.stack {
            stack.extend(bytes.iter().rev());
            if stack.len() > MAX_PUSHED {
                self.stack = None;
            }
        }
    }

    /// Pull `count` bytes, low byte first.
    fn pull(&mut self, count: usize) -> [Byte; 2] {
        let mut bytes = [Byte::Written; 2];
        for byte in &mut bytes[..count] {
            *byte = self
                .stack
                .as_mut()
                .and_then(Vec::pop)
                .unwrap_or(Byte::Written);
        }
        bytes
    }
}

fn index(root: &str) -> Option<usize> {
    REGISTERS.iter().position(|&name| name == root)
}

/// The bytes of A or memory, and of an index register, `instruction` writes.
fn operation_bytes(instruction: &InstructionIr) -> (usize, usize) {
    let (mut data, mut index) = (2, 2);
    for effect in &instruction.effects {
        match effect {
            Effect::Write {
                destination: Location::Memory { bits, .. },
                ..
            } => {
                data = usize::from(bits / 8).min(2);
                index = data;
            }
            Effect::Write {
                destination: Location::Register { slice },
                value,
                ..
            } => match slice.root.as_str() {
                A => data = usize::from(slice.bits / 8),
                // An 8-bit index register is written zero-extended.
                INDEX_X | INDEX_Y if matches!(value, Value::Extend { .. }) => index = 1,
                _ => {}
            },
            _ => {}
        }
    }
    (data, index)
}

fn step(state: &mut State, instruction: &InstructionIr, decoded: &Insn, schema_version: u32) {
    let (a, x, y, d, db) = (0, 1, 2, 3, 4);
    let (a_bytes, x_bytes) = operation_bytes(instruction);
    let name = decoded.mnemonic;
    let copy = |state: &mut State, from: usize, to: usize, count: usize, index: bool| {
        let bytes = state.registers[from];
        state.registers[to][0] = bytes[0];
        if count == 2 {
            state.registers[to][1] = bytes[1];
        } else if index {
            state.registers[to][1] = Byte::Written;
        }
    };
    match name {
        "pha" => state.push(&state.registers[a][..a_bytes].to_vec()),
        "phx" => state.push(&state.registers[x][..x_bytes].to_vec()),
        "phy" => state.push(&state.registers[y][..x_bytes].to_vec()),
        "phd" => state.push(&state.registers[d].to_vec()),
        "phb" => state.push(&state.registers[db][..1].to_vec()),
        "php" | "phk" => state.push(&[Byte::Written]),
        "pea" | "per" | "pei" => state.push(&[Byte::Written; 2]),
        "plp" => {
            state.pull(1);
            state.carry = false;
        }
        "pla" => {
            let bytes = state.pull(a_bytes);
            state.registers[a][..a_bytes].copy_from_slice(&bytes[..a_bytes]);
        }
        "plx" | "ply" => {
            let to = if name == "plx" { x } else { y };
            state.registers[to] = state.pull(x_bytes);
        }
        "pld" => state.registers[d] = state.pull(2),
        "plb" => state.registers[db] = state.pull(1),
        "txa" => copy(state, x, a, a_bytes, false),
        "tya" => copy(state, y, a, a_bytes, false),
        "tax" => copy(state, a, x, x_bytes, true),
        "tay" => copy(state, a, y, x_bytes, true),
        "txy" => copy(state, x, y, x_bytes, true),
        "tyx" => copy(state, y, x, x_bytes, true),
        "tcd" => copy(state, a, d, 2, false),
        "tdc" => copy(state, d, a, 2, false),
        "xba" => state.registers[a].swap(0, 1),
        "sep" | "rep" => {
            if name == "sep" && decoded.operand & u32::from(X) != 0 {
                state.registers[x][1] = Byte::Written;
                state.registers[y][1] = Byte::Written;
            }
            state.carry |= decoded.operand & 1 != 0;
        }
        "clc" | "sec" => state.carry = true,
        "txs" | "tcs" => state.stack = None,
        "xce" => {
            state.stack = None;
            state.carry = false;
        }
        _ => {
            if decoded.mode == Mode::Stack && matches!(name, "sta" | "inc" | "dec") {
                let len = state.stack.as_ref().map_or(0, Vec::len);
                for byte in 0..a_bytes {
                    // `1,s` is the byte on top.
                    if let Some(at) = len.checked_sub(decoded.operand as usize + byte)
                        && let Some(slot) = state.stack.as_mut().and_then(|s| s.get_mut(at))
                    {
                        *slot = Byte::Written;
                    }
                }
            }
            if let [Effect::AbiCall { .. } | Effect::Call { .. }, kept @ ..] =
                instruction.effects.as_slice()
            {
                // Registers the callee hands back (`crate::callee_effects`)
                // follow the call, written with their own value.
                for root in [A, INDEX_X, INDEX_Y] {
                    let keeps = kept.iter().any(|effect| {
                        matches!(effect, Effect::Write {
                            destination: Location::Register { slice }, ..
                        } if slice.root == root)
                    });
                    if !keeps && let Some(index) = index(root) {
                        state.registers[index] = [Byte::Left; 2];
                    }
                }
                state.carry = false;
                return;
            }
            for effect in &instruction.effects {
                let (roots, byte): (Vec<String>, _) = match effect {
                    Effect::BoundedOpaque { registers, .. } => (registers.clone(), Byte::Left),
                    Effect::Opaque { .. } => {
                        state.stack = None;
                        (REGISTERS.map(str::to_owned).to_vec(), Byte::Left)
                    }
                    _ => (
                        effect_variables(effect, schema_version)
                            .into_iter()
                            .flat_map(|(_, written)| written)
                            .filter_map(|variable| match variable {
                                Variable::Register { root } => Some(root),
                                _ => None,
                            })
                            .collect(),
                        Byte::Written,
                    ),
                };
                for root in roots {
                    if root == CARRY {
                        state.carry = false;
                    } else if let Some(index) = index(&root) {
                        let count = if index == a { a_bytes } else { BYTES[index] };
                        state.registers[index][..count].fill(byte);
                    }
                }
            }
        }
    }
}

/// The state at each `rts` or `rtl` of `ir`, by its address, and whether
/// every path from the entry ends at one.
fn returns(ir: &FunctionIr, mapping: Mapping) -> (BTreeMap<u64, State>, bool) {
    let index: BTreeMap<u64, usize> = ir
        .blocks
        .iter()
        .enumerate()
        .map(|(position, block)| (block.start, position))
        .collect();
    let mut returns = BTreeMap::new();
    let Some(&entry) = index.get(&ir.entry) else {
        return (returns, false);
    };
    let mut states: Vec<Option<State>> = vec![None; ir.blocks.len()];
    states[entry] = Some(State::entry());
    let mut closed = true;
    let mut work = vec![entry];
    // Bytes only rise, the stack is only lost and the carry only set, so the
    // passes end; the last one of a block has seen every path to it.
    while let Some(position) = work.pop() {
        let Some(mut state) = states[position].clone() else {
            continue;
        };
        let block = &ir.blocks[position];
        let mut returned = false;
        for instruction in &block.instructions {
            let Some(decoded) = crate::w65816::hex_instruction(
                instruction.address,
                &instruction.bytes.as_str(),
                mapping,
            ) else {
                closed = false;
                continue;
            };
            if matches!(decoded.mnemonic, "rts" | "rtl") {
                returns.insert(instruction.address, state.clone());
                returned = true;
            }
            step(&mut state, instruction, &decoded, ir.schema_version);
        }
        closed &= returned
            || !block.successors.is_empty()
                && block.successors.iter().all(|next| index.contains_key(next));
        for successor in &block.successors {
            let Some(&next) = index.get(successor) else {
                continue;
            };
            let changed = match &mut states[next] {
                Some(old) => old.join(&state),
                empty => {
                    *empty = Some(state.clone());
                    true
                }
            };
            if changed {
                work.push(next);
            }
        }
    }
    (returns, closed)
}

/// By the address of a return instruction: the roots the builder observes.
pub(crate) fn plan(ir: &FunctionIr, mapping: Mapping) -> Plan {
    returns(ir, mapping)
        .0
        .into_iter()
        .filter_map(|(address, state)| {
            let mut left: Vec<&'static str> = (1..REGISTERS.len())
                .filter(|&index| {
                    // The high byte of X and Y does not count.
                    let count = if index == 3 { 2 } else { 1 };
                    (0..count).any(|byte| {
                        let value = state.registers[index][byte];
                        value != Byte::Left && value != Byte::Entry(index as u8, byte as u8)
                    })
                })
                .map(|index| REGISTERS[index])
                .collect();
            if state.carry {
                left.push(CARRY);
            }
            (!left.is_empty()).then_some((address, left))
        })
        .collect()
}

/// Which of A, X and Y every return hands back whole as `ir` received them,
/// through the stack or untouched. None when some path does not end at a
/// return.
pub(crate) fn kept(ir: &FunctionIr, mapping: Mapping) -> Vec<&'static str> {
    let (returns, closed) = returns(ir, mapping);
    if !closed || returns.is_empty() {
        return Vec::new();
    }
    (0..3)
        .filter(|&index| {
            returns.values().all(|state| {
                state.registers[index] == [Byte::Entry(index as u8, 0), Byte::Entry(index as u8, 1)]
            })
        })
        .map(|index| REGISTERS[index])
        .collect()
}

pub(crate) type Plan = BTreeMap<u64, Vec<&'static str>>;

/// Makes a built function partial at each return that leaves such a value.
pub(crate) fn settle(function: &mut Function, plan: &Plan) {
    for position in 0..function.blocks.len() {
        let block = &function.blocks[position];
        if !matches!(block.term, Terminator::Return { .. }) {
            continue;
        }
        let last = (block.first_insn + block.insn_count).checked_sub(1);
        let address = last
            .and_then(|last| function.insns.get(last as usize))
            .map(|insn| insn.address)
            .filter(|address| plan.contains_key(address));
        let left = matches!(&block.term, Terminator::Return { values, .. }
            if values.iter().any(|(loc, _)| matches!(loc, RetLoc::Left(_))));
        if left && let Some(address) = address {
            super::m68k_results::add_issue(function, IssueKind::W65816ValueLeft, address);
        }
    }
    function
        .issues
        .sort_by_key(|issue| (issue.kind, issue.address));
}

#[cfg(test)]
#[path = "w65816_results_tests.rs"]
mod tests;
