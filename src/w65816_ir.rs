//! WDC 65816 semantics for zword IR, from the "W65C816S 8/16-bit
//! Microprocessor" data sheet (WDC).
//!
//! Registers: `w65_a` (the whole 16-bit accumulator, B:A), `w65_x`,
//! `w65_y`, 16 bits each; and three addresses, 32 bits each: `w65_s`, the
//! stack pointer, `w65_d`, the direct page (both in bank 0, so their high
//! halves are zero), and `w65_db`, the data bank as the address it stands
//! for (the bank register times $10000). The status bits are 1-bit roots: `w65_c`, `w65_z`, `w65_i`, `w65_dec`,
//! `w65_v`, `w65_n`, and `w65_e` for emulation mode.
//!
//! The M and X bits are not roots: the decoder knows them (`w65816::trace`)
//! and an instruction's text carries the ones it depends on. An operation
//! on an 8-bit accumulator writes the low byte of `w65_a`. While the index
//! registers are 8 bits wide the processor holds their high bytes at zero,
//! so an indexed operand always reads all 16 bits.
//!
//! Memory is little-endian. An indexed direct page address wraps within
//! bank 0. The stack pointer, and the direct page plus an 8-bit operand, are
//! taken not to pass $FFFF. An absolute address is the data bank plus the operand plus the
//! index, and a carry goes into the bank. The index of a jump table and of a
//! long operand that names ROM through a mirror is taken to stay in the bank
//! (for a mirror, in its half of the bank).
//!
//! Exact: everything but the instructions named here. `adc` and `sbc` in
//! decimal mode and the block moves `mvn` and `mvp` are bounded effects
//! naming the instruction. `brk`, `cop` and `stp` are opaque. A call
//! (`jsr`, `jsl`) is read under `CallConvention::W65816`, which states what
//! is assumed about it.
//!
//! Not modelled: hardware registers that change by themselves (a read of
//! one is an ordinary load), the mirrors of the memory map (two addresses
//! of one byte are two bytes to the IR), and the stack page of emulation
//! mode.

use crate::analysis::{Block, InstructionRecord};
use crate::ir::{
    BinaryOp, CallConvention, ControlTarget, Effect, EffectiveAddress, EffectiveAddressParts,
    InstructionIr, LiftStatus, Location, MipsPredicate, RegisterSlice, SelectCondition, Value,
    opaque,
};
use crate::w65816::{DECIMAL, Insn, M, Mapping, Mode, X};

pub(crate) const A: &str = "w65_a";
pub(crate) const INDEX_X: &str = "w65_x";
pub(crate) const INDEX_Y: &str = "w65_y";
pub(crate) const S: &str = "w65_s";
pub(crate) const D: &str = "w65_d";
pub(crate) const DB: &str = "w65_db";
pub(crate) const CARRY: &str = "w65_c";
const ZERO: &str = "w65_z";
const IRQ: &str = "w65_i";
const DEC: &str = "w65_dec";
const OVERFLOW: &str = "w65_v";
const NEGATIVE: &str = "w65_n";
const EMULATION: &str = "w65_e";

/// 1-bit roots, for `crate::ir::register_root_bits`.
pub(crate) fn is_bit_root(root: &str) -> bool {
    matches!(
        root,
        CARRY | ZERO | IRQ | DEC | OVERFLOW | NEGATIVE | EMULATION
    )
}

/// 16-bit roots, for `crate::ir::register_root_bits`.
pub(crate) fn is_word_root(root: &str) -> bool {
    matches!(root, A | INDEX_X | INDEX_Y)
}

/// 32-bit roots: addresses.
pub(crate) fn is_address_root(root: &str) -> bool {
    matches!(root, S | D | DB)
}

fn constant(value: u64, bits: u16) -> Value {
    Value::Constant {
        value: value & ((1 << bits) - 1),
        bits,
    }
}

fn binary(op: BinaryOp, left: Value, right: Value, bits: u16) -> Value {
    Value::Binary {
        op,
        left: Box::new(left),
        right: Box::new(right),
        bits,
    }
}

/// `value` (of `from` bits) at `to` bits, zero-extended.
fn widen(value: Value, from: u16, to: u16) -> Value {
    match value {
        value if from == to => value,
        Value::Constant { value, .. } => constant(value, to),
        value => Value::Extend {
            value: Box::new(value),
            bits: to,
            signed: false,
        },
    }
}

fn select(condition: Value, when_true: Value, when_false: Value, bits: u16) -> Value {
    Value::Select {
        condition: SelectCondition::Compare {
            predicate: MipsPredicate::Ne,
            operands: Box::new([widen(condition, 1, 32), constant(0, 32)]),
        },
        when_true: Box::new(when_true),
        when_false: Box::new(when_false),
        bits,
    }
}

/// 1 when `left predicate right` holds on `bits`-bit operands.
fn test(predicate: MipsPredicate, left: Value, right: Value, bits: u16) -> Value {
    Value::Select {
        condition: SelectCondition::Compare {
            predicate,
            operands: Box::new([widen(left, bits, 32), widen(right, bits, 32)]),
        },
        when_true: Box::new(constant(1, 1)),
        when_false: Box::new(constant(0, 1)),
        bits: 1,
    }
}

fn is_zero(value: Value, bits: u16) -> Value {
    test(MipsPredicate::Eq, value, constant(0, bits), bits)
}

/// Bit `index` of a `bits`-bit value.
fn bit_of(value: Value, index: u16, bits: u16) -> Value {
    test(
        MipsPredicate::Ne,
        binary(BinaryOp::And, value, constant(1 << index, bits), bits),
        constant(0, bits),
        bits,
    )
}

/// The sign of `value`.
fn sign(value: Value) -> Value {
    Value::Select {
        condition: SelectCondition::Compare {
            predicate: MipsPredicate::Lt,
            operands: Box::new([
                Value::Extend {
                    value: Box::new(value),
                    bits: 32,
                    signed: true,
                },
                constant(0, 32),
            ]),
        },
        when_true: Box::new(constant(1, 1)),
        when_false: Box::new(constant(0, 1)),
        bits: 1,
    }
}

fn slice(root: &str, bits: u16) -> RegisterSlice {
    RegisterSlice {
        root: root.into(),
        low_bit: 0,
        bits: bits as u8,
    }
}

fn read(root: &str, bits: u16) -> Value {
    Value::Read {
        location: Box::new(Location::Register {
            slice: slice(root, bits),
        }),
    }
}

fn write(root: &str, value: Value, bits: u16) -> Effect {
    Effect::Write {
        destination: Location::Register {
            slice: slice(root, bits),
        },
        value,
        zero_extend_upper: false,
    }
}

fn address(
    base: Option<&str>,
    index: Option<&str>,
    displacement: u32,
    bits: u8,
) -> EffectiveAddress {
    let absolute = (base.is_none() && index.is_none()).then_some(u64::from(displacement));
    EffectiveAddress::from(EffectiveAddressParts {
        segment: None,
        linear_bits: None,
        base: base.map(|root| slice(root, u16::from(bits))),
        index: index.map(|root| slice(root, 16)),
        index_signed: false,
        scale: 1,
        displacement: if absolute.is_some() {
            0
        } else {
            i64::from(displacement)
        },
        address_bits: bits,
        absolute,
    })
}

fn load(address: EffectiveAddress, bits: u16) -> Value {
    Value::Read {
        location: Box::new(Location::Memory { address, bits }),
    }
}

/// Where an operand is in memory.
enum Place {
    At(EffectiveAddress),
    /// Through a pointer in memory: a 32-bit address.
    Computed(Value),
}

impl Place {
    fn load(&self, bits: u16) -> Value {
        match self {
            Self::At(address) => load(address.clone(), bits),
            Self::Computed(address) => Value::LoadAt {
                address: Box::new(address.clone()),
                bits,
            },
        }
    }

    fn store(self, value: Value, bits: u16) -> Effect {
        match self {
            Self::At(address) => Effect::Write {
                destination: Location::Memory { address, bits },
                value,
                zero_extend_upper: false,
            },
            Self::Computed(address) => Effect::StoreAt {
                address,
                value,
                bits,
            },
        }
    }
}

/// The memory operand of `i`; `None` for the other addressing modes.
fn place(i: &Insn, mapping: Mapping) -> Option<Place> {
    let v = i.operand;
    let direct =
        |index: Option<&str>| address(Some(D), index, v, if index.is_some() { 16 } else { 32 });
    let bank = i.address & 0xff_0000;
    let pointer = |address: EffectiveAddress| {
        binary(
            BinaryOp::Add,
            read(DB, 32),
            widen(load(address, 16), 16, 32),
            32,
        )
    };
    let indexed = |base: Value| binary(BinaryOp::Add, base, widen(read(INDEX_Y, 16), 16, 32), 32);
    Some(match i.mode {
        Mode::Dp => Place::At(direct(None)),
        Mode::DpX => Place::At(direct(Some(INDEX_X))),
        Mode::DpY => Place::At(direct(Some(INDEX_Y))),
        Mode::DpInd => Place::Computed(pointer(direct(None))),
        Mode::DpXInd => Place::Computed(pointer(direct(Some(INDEX_X)))),
        Mode::DpIndY => Place::Computed(indexed(pointer(direct(None)))),
        Mode::DpLong => Place::Computed(widen(load(direct(None), 24), 24, 32)),
        Mode::DpLongY => Place::Computed(indexed(widen(load(direct(None), 24), 24, 32))),
        Mode::Stack => Place::At(address(Some(S), None, v, 32)),
        Mode::StackIndY => Place::Computed(indexed(pointer(address(Some(S), None, v, 32)))),
        Mode::Abs => Place::At(address(Some(DB), None, v, 32)),
        Mode::AbsX => Place::At(address(Some(DB), Some(INDEX_X), v, 32)),
        Mode::AbsY => Place::At(address(Some(DB), Some(INDEX_Y), v, 32)),
        Mode::Long => Place::At(address(None, None, mapping.canonical(v).unwrap_or(v), 32)),
        Mode::LongX => Place::At(address(
            None,
            Some(INDEX_X),
            mapping.canonical(v).unwrap_or(v),
            32,
        )),
        // Jump and call tables are in the program bank; the pointers of
        // the other indirect jumps are in bank 0.
        Mode::AbsXInd => Place::At(address(None, Some(INDEX_X), bank | v, 32)),
        Mode::AbsInd | Mode::AbsIndLong => Place::At(address(None, None, v, 32)),
        _ => return None,
    })
}

struct Cx {
    effects: Vec<Effect>,
}

impl Cx {
    fn set(&mut self, root: &str, value: Value) {
        let bits = if is_bit_root(root) {
            1
        } else if is_address_root(root) {
            32
        } else {
            16
        };
        self.effects.push(write(root, value, bits));
    }

    fn set_a(&mut self, value: Value, bits: u16) {
        self.effects.push(write(A, value, bits));
    }

    /// Write an index register: 8 bits wide, its high byte is zero.
    fn set_index(&mut self, root: &str, value: Value, bits: u16) {
        self.set(root, widen(value, bits, 16));
    }

    fn zero_negative(&mut self, value: &Value, bits: u16) {
        self.set(ZERO, is_zero(value.clone(), bits));
        self.set(NEGATIVE, sign(value.clone()));
    }

    /// Push a `bits`-bit value: the stack pointer addresses the free byte.
    fn push(&mut self, value: Value, bits: u16) {
        let bytes = u32::from(bits / 8);
        let slot = address(Some(S), None, 0, 32);
        let slot = if bytes == 1 {
            slot
        } else {
            let mut slot = slot;
            slot.displacement = 1 - i64::from(bytes);
            slot
        };
        self.effects.push(Place::At(slot).store(value, bits));
        self.move_stack(0_u32.wrapping_sub(bytes));
    }

    /// Pull a `bits`-bit value.
    fn pull(&mut self, bits: u16) -> Value {
        self.move_stack(u32::from(bits / 8));
        load(address(Some(S), None, 1, 32), bits)
    }

    fn move_stack(&mut self, by: u32) {
        let (op, amount) = if (by as i32) < 0 {
            (BinaryOp::Subtract, by.wrapping_neg())
        } else {
            (BinaryOp::Add, by)
        };
        self.set(
            S,
            binary(op, read(S, 32), constant(u64::from(amount), 32), 32),
        );
    }
}

/// The status byte `php` pushes, with the width bits the text gives.
fn status_byte(widths: u8) -> Value {
    let mut value = constant(u64::from(widths & (M | X)), 8);
    for (root, bit) in [
        (CARRY, 0),
        (ZERO, 1),
        (IRQ, 2),
        (DEC, 3),
        (OVERFLOW, 6),
        (NEGATIVE, 7),
    ] {
        value = binary(
            BinaryOp::Or,
            value,
            binary(
                BinaryOp::ShiftLeft,
                widen(read(root, 1), 1, 8),
                constant(bit, 8),
                8,
            ),
            8,
        );
    }
    value
}

/// Lift one block. `None` for `convention` leaves a call unsummarized.
pub(crate) fn lift_block(
    block: &Block,
    mapping: Mapping,
    convention: Option<CallConvention>,
) -> Vec<InstructionIr> {
    block
        .instructions
        .iter()
        .map(|record| {
            let Some(instruction) = crate::w65816::record_instruction(
                record.address,
                &record.bytes.as_str(),
                &record.text,
                mapping,
            )
            .filter(|_| record.flow != "invalid") else {
                return opaque(record, "invalid or unrecognized 65816 instruction bytes");
            };
            lift(record, &instruction, mapping, convention)
        })
        .collect()
}

fn lift(
    record: &InstructionRecord,
    instruction: &Insn,
    mapping: Mapping,
    convention: Option<CallConvention>,
) -> InstructionIr {
    let mut cx = Cx {
        effects: Vec::new(),
    };
    let status = match lift_one(&mut cx, instruction, mapping, convention) {
        Some(status) => status,
        None => {
            cx.effects = vec![unmodelled(instruction)];
            if matches!(cx.effects[0], Effect::Opaque { .. }) {
                LiftStatus::Opaque
            } else {
                LiftStatus::Partial
            }
        }
    };
    if cx.effects.is_empty() {
        cx.effects.push(Effect::Nop);
    }
    InstructionIr {
        address: record.address,
        size: record.size,
        bytes: record.bytes.as_str().into(),
        status,
        effects: cx.effects,
        pe_import: None,
    }
}

fn unmodelled(i: &Insn) -> Effect {
    let (reason, registers, memory): (_, &[&str], _) = match i.mnemonic {
        "adc" | "sbc" => (
            format!("65816 decimal {}", i.mnemonic),
            &[A, CARRY, ZERO, OVERFLOW, NEGATIVE],
            false,
        ),
        "mvn" | "mvp" => (
            format!(
                "65816 {}: block move from bank ${:02x} to bank ${:02x}",
                i.mnemonic,
                i.operand >> 8,
                i.operand & 0xff
            ),
            &[A, INDEX_X, INDEX_Y, DB],
            true,
        ),
        // An interrupt handler may run before the next instruction.
        "wai" => ("65816 wai: wait for interrupt".to_owned(), &[], true),
        name => {
            return Effect::Opaque {
                reason: format!("65816 {name}"),
            };
        }
    };
    Effect::BoundedOpaque {
        reason,
        registers: registers.iter().map(|&root| root.to_owned()).collect(),
        segment_bases: Vec::new(),
        flags: false,
        direction_flag: false,
        memory,
    }
}

fn lift_one(
    cx: &mut Cx,
    i: &Insn,
    mapping: Mapping,
    convention: Option<CallConvention>,
) -> Option<LiftStatus> {
    let state = match i.state {
        Some(state) => state,
        None if i.relevant_state() == 0 => 0,
        None => return None,
    };
    // The width of the operation the text gives.
    let a_bits: u16 = if state & M != 0 { 8 } else { 16 };
    let x_bits: u16 = if state & X != 0 { 8 } else { 16 };
    let place = place(i, mapping);
    let operand = |bits: u16| match (&place, i.mode) {
        (Some(place), _) => Some(place.load(bits)),
        (None, Mode::ImmA | Mode::ImmX | Mode::Imm8) => Some(constant(u64::from(i.operand), bits)),
        (None, Mode::Accumulator) => Some(read(A, bits)),
        _ => None,
    };
    match i.mnemonic {
        "nop" | "wdm" => {}
        "lda" => {
            let value = operand(a_bits)?;
            cx.zero_negative(&value, a_bits);
            cx.set_a(value, a_bits);
        }
        "ldx" | "ldy" => {
            let value = operand(x_bits)?;
            cx.zero_negative(&value, x_bits);
            cx.set_index(index_root(i.mnemonic), value, x_bits);
        }
        "sta" => cx.effects.push(place?.store(read(A, a_bits), a_bits)),
        "stz" => cx.effects.push(place?.store(constant(0, a_bits), a_bits)),
        "stx" | "sty" => cx
            .effects
            .push(place?.store(read(index_root(i.mnemonic), x_bits), x_bits)),
        "ora" | "and" | "eor" => {
            let op = match i.mnemonic {
                "ora" => BinaryOp::Or,
                "and" => BinaryOp::And,
                _ => BinaryOp::Xor,
            };
            let value = binary(op, read(A, a_bits), operand(a_bits)?, a_bits);
            cx.zero_negative(&value, a_bits);
            cx.set_a(value, a_bits);
        }
        "adc" | "sbc" if state & DECIMAL != 0 => return None,
        "adc" | "sbc" => {
            let bits = a_bits;
            let add = i.mnemonic == "adc";
            let old = read(A, bits);
            let source = operand(bits)?;
            let carry = |to| widen(read(CARRY, 1), 1, to);
            // `sbc` subtracts the source and the borrow, 1 - C.
            let borrow = |to| binary(BinaryOp::Subtract, constant(1, to), carry(to), to);
            let op = if add {
                BinaryOp::Add
            } else {
                BinaryOp::Subtract
            };
            let value = binary(
                op,
                binary(op, old.clone(), source.clone(), bits),
                if add { carry(bits) } else { borrow(bits) },
                bits,
            );
            let (wide_old, wide_source) = (
                widen(old.clone(), bits, 32),
                widen(source.clone(), bits, 32),
            );
            let carried = if add {
                test(
                    MipsPredicate::Geu,
                    binary(
                        BinaryOp::Add,
                        binary(BinaryOp::Add, wide_old, wide_source, 32),
                        carry(32),
                        32,
                    ),
                    constant(1 << bits, 32),
                    32,
                )
            } else {
                test(
                    MipsPredicate::Geu,
                    wide_old,
                    binary(BinaryOp::Add, wide_source, borrow(32), 32),
                    32,
                )
            };
            let changed = binary(BinaryOp::Xor, old.clone(), value.clone(), bits);
            let other = if add {
                binary(BinaryOp::Xor, source, value.clone(), bits)
            } else {
                binary(BinaryOp::Xor, old, source, bits)
            };
            cx.set(OVERFLOW, sign(binary(BinaryOp::And, changed, other, bits)));
            cx.set(CARRY, carried);
            cx.zero_negative(&value, bits);
            cx.set_a(value, bits);
        }
        "cmp" | "cpx" | "cpy" => {
            let (root, bits) = match i.mnemonic {
                "cmp" => (A, a_bits),
                name => (index_root(name), x_bits),
            };
            let (left, right) = (read(root, bits), operand(bits)?);
            cx.set(
                CARRY,
                test(MipsPredicate::Geu, left.clone(), right.clone(), bits),
            );
            cx.set(
                ZERO,
                test(MipsPredicate::Eq, left.clone(), right.clone(), bits),
            );
            cx.set(
                NEGATIVE,
                sign(binary(BinaryOp::Subtract, left, right, bits)),
            );
        }
        "bit" => {
            let source = operand(a_bits)?;
            cx.set(
                ZERO,
                is_zero(
                    binary(BinaryOp::And, read(A, a_bits), source.clone(), a_bits),
                    a_bits,
                ),
            );
            if place.is_some() {
                cx.set(NEGATIVE, sign(source.clone()));
                cx.set(OVERFLOW, bit_of(source, a_bits - 2, a_bits));
            }
        }
        "tsb" | "trb" => {
            let old = operand(a_bits)?;
            let a = read(A, a_bits);
            cx.set(
                ZERO,
                is_zero(
                    binary(BinaryOp::And, a.clone(), old.clone(), a_bits),
                    a_bits,
                ),
            );
            let value = if i.mnemonic == "tsb" {
                binary(BinaryOp::Or, old, a, a_bits)
            } else {
                let keep = binary(BinaryOp::Xor, a, constant(0xffff, a_bits), a_bits);
                binary(BinaryOp::And, old, keep, a_bits)
            };
            cx.effects.push(place?.store(value, a_bits));
        }
        "asl" | "lsr" | "rol" | "ror" | "inc" | "dec" => {
            let bits = a_bits;
            let old = operand(bits)?;
            let one = || constant(1, bits);
            let left = matches!(i.mnemonic, "asl" | "rol");
            let mut value = match i.mnemonic {
                "inc" => binary(BinaryOp::Add, old.clone(), one(), bits),
                "dec" => binary(BinaryOp::Subtract, old.clone(), one(), bits),
                _ if left => binary(BinaryOp::ShiftLeft, old.clone(), one(), bits),
                _ => binary(BinaryOp::ShiftRight, old.clone(), one(), bits),
            };
            if matches!(i.mnemonic, "rol" | "ror") {
                let carry = widen(read(CARRY, 1), 1, bits);
                let carry = if left {
                    carry
                } else {
                    binary(
                        BinaryOp::ShiftLeft,
                        carry,
                        constant(u64::from(bits - 1), bits),
                        bits,
                    )
                };
                value = binary(BinaryOp::Or, value, carry, bits);
            }
            if left {
                cx.set(CARRY, sign(old));
            } else if matches!(i.mnemonic, "lsr" | "ror") {
                cx.set(CARRY, bit_of(old, 0, bits));
            }
            cx.zero_negative(&value, bits);
            match place {
                Some(place) => cx.effects.push(place.store(value, bits)),
                None => cx.set_a(value, bits),
            }
        }
        "inx" | "iny" | "dex" | "dey" => {
            let root = index_root(i.mnemonic);
            let op = if i.mnemonic.starts_with("in") {
                BinaryOp::Add
            } else {
                BinaryOp::Subtract
            };
            let value = binary(op, read(root, x_bits), constant(1, x_bits), x_bits);
            cx.zero_negative(&value, x_bits);
            cx.set_index(root, value, x_bits);
        }
        "tax" | "tay" | "tsx" | "txy" | "tyx" => {
            let from = match i.mnemonic {
                "tax" | "tay" => A,
                "tsx" => S,
                "txy" => INDEX_X,
                _ => INDEX_Y,
            };
            let value = read(from, x_bits);
            cx.zero_negative(&value, x_bits);
            cx.set_index(index_root(i.mnemonic), value, x_bits);
        }
        "txa" | "tya" => {
            let from = if i.mnemonic == "txa" {
                INDEX_X
            } else {
                INDEX_Y
            };
            let value = read(from, a_bits);
            cx.zero_negative(&value, a_bits);
            cx.set_a(value, a_bits);
        }
        "txs" => cx.set(S, widen(read(INDEX_X, 16), 16, 32)),
        "tcs" => cx.set(S, widen(read(A, 16), 16, 32)),
        "tcd" | "tdc" | "tsc" => {
            let (from, to) = match i.mnemonic {
                "tcd" => (A, D),
                "tdc" => (D, A),
                _ => (S, A),
            };
            cx.zero_negative(&read(from, 16), 16);
            let to_bits = if is_address_root(to) { 32 } else { 16 };
            cx.set(to, widen(read(from, 16), 16, to_bits));
        }
        "xba" => {
            let old = read(A, 16);
            let eight = || constant(8, 16);
            let high = binary(BinaryOp::ShiftRight, old.clone(), eight(), 16);
            let value = binary(
                BinaryOp::Or,
                binary(BinaryOp::ShiftLeft, old, eight(), 16),
                high.clone(),
                16,
            );
            cx.zero_negative_low(high);
            cx.set(A, value);
        }
        "clc" => cx.set(CARRY, constant(0, 1)),
        "sec" => cx.set(CARRY, constant(1, 1)),
        "cli" => cx.set(IRQ, constant(0, 1)),
        "sei" => cx.set(IRQ, constant(1, 1)),
        "cld" => cx.set(DEC, constant(0, 1)),
        "sed" => cx.set(DEC, constant(1, 1)),
        "clv" => cx.set(OVERFLOW, constant(0, 1)),
        "rep" | "sep" => {
            let set = i.mnemonic == "sep";
            for (root, bit) in [
                (CARRY, 0),
                (ZERO, 1),
                (IRQ, 2),
                (DEC, 3),
                (OVERFLOW, 6),
                (NEGATIVE, 7),
            ] {
                if i.operand >> bit & 1 == 1 {
                    cx.set(root, constant(u64::from(set), 1));
                }
            }
            if set && i.operand as u8 & X != 0 {
                for root in [INDEX_X, INDEX_Y] {
                    cx.set_index(root, read(root, 8), 8);
                }
            }
        }
        "xce" => {
            let enter = || read(CARRY, 1);
            cx.set(CARRY, read(EMULATION, 1));
            cx.set(EMULATION, enter());
            for root in [INDEX_X, INDEX_Y] {
                cx.set(
                    root,
                    select(enter(), widen(read(root, 8), 8, 16), read(root, 16), 16),
                );
            }
            let page = binary(
                BinaryOp::Or,
                widen(read(S, 8), 8, 32),
                constant(0x100, 32),
                32,
            );
            cx.set(S, select(enter(), page, read(S, 32), 32));
        }
        "pha" => cx.push(read(A, a_bits), a_bits),
        "phx" | "phy" => cx.push(read(index_root(i.mnemonic), x_bits), x_bits),
        "phd" => cx.push(read(D, 16), 16),
        "phk" => cx.push(constant(u64::from(i.address >> 16), 8), 8),
        "phb" => cx.push(
            Value::Read {
                location: Box::new(Location::Register {
                    slice: RegisterSlice {
                        root: DB.into(),
                        low_bit: 16,
                        bits: 8,
                    },
                }),
            },
            8,
        ),
        "php" => cx.push(status_byte(state), 8),
        "pea" => cx.push(constant(u64::from(i.operand), 16), 16),
        "per" => cx.push(
            constant(u64::from(i.next().wrapping_add(i.operand)), 16),
            16,
        ),
        // `pei (dp)` pushes the word at the direct page address.
        "pei" => cx.push(load(address(Some(D), None, i.operand, 32), 16), 16),
        "pla" => {
            let value = cx.pull(a_bits);
            cx.zero_negative(&value, a_bits);
            cx.set_a(value, a_bits);
        }
        "plx" | "ply" => {
            let value = cx.pull(x_bits);
            cx.zero_negative(&value, x_bits);
            cx.set_index(index_root(i.mnemonic), value, x_bits);
        }
        "pld" => {
            let value = cx.pull(16);
            cx.zero_negative(&value, 16);
            cx.set(D, widen(value, 16, 32));
        }
        "plb" => {
            let value = cx.pull(8);
            cx.zero_negative(&value, 8);
            cx.set(
                DB,
                binary(
                    BinaryOp::ShiftLeft,
                    widen(value, 8, 32),
                    constant(16, 32),
                    32,
                ),
            );
        }
        "plp" => {
            let status = cx.pull(8);
            for (root, bit) in [
                (CARRY, 0),
                (ZERO, 1),
                (IRQ, 2),
                (DEC, 3),
                (OVERFLOW, 6),
                (NEGATIVE, 7),
            ] {
                cx.set(root, bit_of(status.clone(), bit, 8));
            }
            // A pulled X bit clears the high bytes of the index registers.
            // They are clear already when the registers are 8 bits wide.
            if x_bits == 16 {
                for root in [INDEX_X, INDEX_Y] {
                    cx.set(
                        root,
                        select(
                            bit_of(status.clone(), 4, 8),
                            widen(read(root, 8), 8, 16),
                            read(root, 16),
                            16,
                        ),
                    );
                }
            }
        }
        "beq" | "bne" | "bcs" | "bcc" | "bmi" | "bpl" | "bvs" | "bvc" => {
            let (root, set) = match i.mnemonic {
                "beq" => (ZERO, true),
                "bne" => (ZERO, false),
                "bcs" => (CARRY, true),
                "bcc" => (CARRY, false),
                "bmi" => (NEGATIVE, true),
                "bpl" => (NEGATIVE, false),
                "bvs" => (OVERFLOW, true),
                _ => (OVERFLOW, false),
            };
            cx.effects.push(Effect::RiscvBranch {
                target: u64::from(i.target?),
                predicate: if set {
                    MipsPredicate::Ne
                } else {
                    MipsPredicate::Eq
                },
                left: widen(read(root, 1), 1, 32),
                right: Box::new(constant(0, 32)),
            });
        }
        "bra" | "brl" | "jmp" | "jml" => cx.effects.push(Effect::Branch {
            target: control_target(i, place)?,
            condition: None,
        }),
        "jsr" | "jsl" => {
            // What the call and its return do to the stack cancels out, so
            // the push of the return address is not written.
            let target = control_target(i, place)?;
            cx.effects.push(match convention {
                Some(convention) => Effect::AbiCall {
                    target,
                    convention,
                    link_address: None,
                    go_evidence: None,
                },
                None => Effect::Call { target },
            });
            return Some(LiftStatus::Partial);
        }
        "rts" | "rtl" | "rti" => {
            // `rts` and `rtl` return to the byte after the pushed address.
            let (offset, bits, bytes, plus) = match i.mnemonic {
                "rts" => (1, 16, 2, 1),
                "rtl" => (1, 24, 3, 1),
                // Above the status byte. The status bits it restores are
                // the interrupted code's.
                _ => (2, 24, 4, 0),
            };
            let pushed = widen(load(address(Some(S), None, offset, 32), bits), bits, 32);
            let bank = if bits == 24 {
                binary(BinaryOp::And, pushed.clone(), constant(0xff_0000, 32), 32)
            } else {
                constant(u64::from(i.address & 0xff_0000), 32)
            };
            let next = binary(
                BinaryOp::And,
                binary(BinaryOp::Add, pushed, constant(plus, 32), 32),
                constant(0xffff, 32),
                32,
            );
            cx.effects.push(Effect::RegisterReturn {
                target: binary(BinaryOp::Or, next, bank, 32),
            });
            cx.move_stack(bytes);
        }
        _ => return None,
    }
    Some(LiftStatus::Exact)
}

impl Cx {
    /// Z and N from the low byte of a 16-bit value.
    fn zero_negative_low(&mut self, value: Value) {
        let low = binary(BinaryOp::And, value, constant(0xff, 16), 16);
        self.set(ZERO, is_zero(low.clone(), 16));
        self.set(NEGATIVE, bit_of(low, 7, 16));
    }
}

/// The index register an instruction names: `ldx`, `inx`, `tax`, `cpx`.
fn index_root(mnemonic: &str) -> &'static str {
    if mnemonic.ends_with('x') {
        INDEX_X
    } else {
        INDEX_Y
    }
}

fn control_target(i: &Insn, place: Option<Place>) -> Option<ControlTarget> {
    if let Some(address) = i.target {
        return Some(ControlTarget::Direct {
            address: u64::from(address),
        });
    }
    let place = place?;
    let value = if i.mode == Mode::AbsIndLong {
        widen(place.load(24), 24, 32)
    } else {
        binary(
            BinaryOp::Or,
            widen(place.load(16), 16, 32),
            constant(u64::from(i.address & 0xff_0000), 32),
            32,
        )
    };
    Some(ControlTarget::Indirect { value })
}

#[cfg(test)]
#[path = "w65816_ir_tests.rs"]
mod tests;
