//! Semantics of the 65816 lift, checked by evaluating the lifted effects on
//! concrete state.

use std::collections::{BTreeMap, HashMap};

use super::*;

const FLAGS: [(&str, u8); 6] = [
    (CARRY, 0),
    (ZERO, 1),
    (IRQ, 2),
    (DEC, 3),
    (OVERFLOW, 6),
    (NEGATIVE, 7),
];

/// Register and memory state. Every effect of one instruction reads the
/// state before the instruction; the writes land afterwards.
#[derive(Default, Clone)]
struct Machine {
    registers: HashMap<String, u64>,
    memory: BTreeMap<u32, u8>,
}

fn mask(bits: u16) -> u64 {
    (1 << bits) - 1
}

fn signed(value: u64, bits: u16) -> i64 {
    let shift = 64 - u32::from(bits);
    ((value << shift) as i64) >> shift
}

fn bits_of(value: &Value) -> u16 {
    match value {
        Value::Read { location } => match location.as_ref() {
            Location::Register { slice } => u16::from(slice.bits),
            Location::Memory { bits, .. } => *bits,
        },
        Value::Constant { bits, .. }
        | Value::Extend { bits, .. }
        | Value::Binary { bits, .. }
        | Value::LoadAt { bits, .. }
        | Value::Select { bits, .. } => *bits,
        other => panic!("value form the 65816 lift does not use: {other:?}"),
    }
}

/// The IR names ROM by its canonical address, so memory is kept by that.
fn canonical(address: u64) -> u32 {
    let address = address as u32 & 0xff_ffff;
    Mapping::HiRom.canonical(address).unwrap_or(address)
}

impl Machine {
    fn get(&self, root: &str) -> u64 {
        self.registers.get(root).copied().unwrap_or(0)
    }

    fn set(&mut self, root: &str, value: u64) {
        self.registers.insert(root.to_owned(), value);
    }

    fn slice(&self, slice: &RegisterSlice) -> u64 {
        self.get(&slice.root) >> slice.low_bit & mask(u16::from(slice.bits))
    }

    fn address(&self, address: &EffectiveAddress) -> u64 {
        let base = address.base.as_ref().map_or(0, |base| self.slice(base));
        let index = address.index.as_ref().map_or(0, |index| self.slice(index));
        address
            .absolute
            .unwrap_or(0)
            .wrapping_add(base)
            .wrapping_add(index)
            .wrapping_add(address.displacement as u64)
            & mask(u16::from(address.address_bits))
    }

    fn load(&self, address: u64, bits: u16) -> u64 {
        (0..u64::from(bits / 8)).fold(0, |value, offset| {
            let byte = self.memory.get(&canonical(address + offset));
            value | u64::from(byte.copied().unwrap_or(0)) << (8 * offset)
        })
    }

    fn store(&mut self, address: u64, value: u64, bits: u16) {
        for offset in 0..u64::from(bits / 8) {
            self.memory
                .insert(canonical(address + offset), (value >> (8 * offset)) as u8);
        }
    }

    fn holds(&self, predicate: MipsPredicate, left: &Value, right: &Value) -> bool {
        assert_eq!((bits_of(left), bits_of(right)), (32, 32));
        let (a, b) = (self.value(left), self.value(right));
        match predicate {
            MipsPredicate::Eq => a == b,
            MipsPredicate::Ne => a != b,
            MipsPredicate::Geu => a >= b,
            MipsPredicate::Lt => signed(a, 32) < signed(b, 32),
            other => panic!("predicate the 65816 lift does not use: {other:?}"),
        }
    }

    fn value(&self, value: &Value) -> u64 {
        match value {
            Value::Read { location } => match location.as_ref() {
                Location::Register { slice } => self.slice(slice),
                Location::Memory { address, bits } => self.load(self.address(address), *bits),
            },
            Value::LoadAt { address, bits } => {
                assert_eq!(bits_of(address), 32);
                self.load(self.value(address), *bits)
            }
            Value::Constant { value, bits } => value & mask(*bits),
            Value::Extend {
                value: inner,
                bits,
                signed: sign,
            } => {
                let from = bits_of(inner);
                assert!(from < *bits, "{value:?}");
                let inner = self.value(inner);
                if *sign {
                    signed(inner, from) as u64 & mask(*bits)
                } else {
                    inner
                }
            }
            Value::Select {
                condition:
                    SelectCondition::Compare {
                        predicate,
                        operands,
                    },
                when_true,
                when_false,
                bits,
            } => {
                assert_eq!((bits_of(when_true), bits_of(when_false)), (*bits, *bits));
                if self.holds(*predicate, &operands[0], &operands[1]) {
                    self.value(when_true)
                } else {
                    self.value(when_false)
                }
            }
            Value::Binary {
                op,
                left,
                right,
                bits,
            } => {
                assert_eq!((bits_of(left), bits_of(right)), (*bits, *bits), "{value:?}");
                let (a, b) = (self.value(left), self.value(right));
                let result = match op {
                    BinaryOp::Add => a.wrapping_add(b),
                    BinaryOp::Subtract => a.wrapping_sub(b),
                    BinaryOp::And => a & b,
                    BinaryOp::Or => a | b,
                    BinaryOp::Xor => a ^ b,
                    BinaryOp::ShiftLeft => a << b,
                    BinaryOp::ShiftRight => a >> b,
                    other => panic!("operation the 65816 lift does not use: {other:?}"),
                };
                result & mask(*bits)
            }
            other => panic!("value form the 65816 lift does not use: {other:?}"),
        }
    }

    /// Apply one instruction; where it goes when it transfers.
    fn step(&mut self, effects: &[Effect]) -> Option<u64> {
        let before = self.clone();
        let mut next = None;
        for effect in effects {
            match effect {
                Effect::Nop => {}
                Effect::Write {
                    destination,
                    value,
                    zero_extend_upper: false,
                } => {
                    let bits = bits_of(value);
                    let value = before.value(value);
                    match destination {
                        Location::Register { slice } => {
                            assert_eq!(bits, u16::from(slice.bits), "{effect:?}");
                            let field = mask(bits) << slice.low_bit;
                            let old = self.get(&slice.root);
                            self.set(&slice.root, old & !field | value << slice.low_bit);
                        }
                        Location::Memory { address, bits: to } => {
                            assert_eq!(bits, *to);
                            self.store(before.address(address), value, bits);
                        }
                    }
                }
                Effect::StoreAt {
                    address,
                    bits,
                    value,
                } => {
                    assert_eq!((bits_of(address), bits_of(value)), (32, *bits));
                    self.store(before.value(address), before.value(value), *bits);
                }
                Effect::RiscvBranch {
                    target,
                    predicate,
                    left,
                    right,
                } => {
                    if before.holds(*predicate, left, right) {
                        next = Some(*target);
                    }
                }
                Effect::Branch { target, .. } | Effect::Call { target } => {
                    next = Some(match target {
                        ControlTarget::Direct { address } => *address,
                        ControlTarget::Indirect { value } => before.value(value),
                    });
                }
                Effect::RegisterReturn { target } => next = Some(before.value(target)),
                other => panic!("effect the evaluator does not know: {other:?}"),
            }
        }
        next
    }

    fn status(&self) -> u8 {
        FLAGS.iter().fold(0, |status, &(root, bit)| {
            status | (self.get(root) as u8) << bit
        })
    }

    fn set_status(&mut self, status: u8) {
        for (root, bit) in FLAGS {
            self.set(root, u64::from(status >> bit & 1));
        }
    }
}

fn lifted(address: u64, bytes: &[u8], state: u8) -> InstructionIr {
    let instruction =
        crate::w65816::decode(address, bytes, Some(state), Mapping::HiRom).expect("decoded");
    let bytes = &bytes[..usize::from(instruction.len)];
    let hex: String = bytes.iter().map(|byte| format!("{byte:02x}")).collect();
    let record = InstructionRecord {
        address,
        size: u32::from(instruction.len),
        bytes: crate::analysis::RecordBytes::new(bytes),
        text: instruction.to_string(),
        flow: "next".into(),
        successors: smallvec::SmallVec::new(),
        thumb_it: None,
        jump_table: None,
        go_call: None,
        pe_import: None,
        xbe_kernel_import: None,
    };
    // As a saved result is lifted: from the bytes and the text.
    let saved = crate::w65816::record_instruction(address, &hex, &record.text, Mapping::HiRom)
        .expect("a saved instruction");
    lift(&record, &saved, Mapping::HiRom, None)
}

/// One instruction at $C08000 on `machine`.
fn run(machine: &mut Machine, bytes: &[u8], widths: u8) -> Option<u64> {
    let ir = lifted(0xc0_8000, bytes, widths);
    machine.step(&ir.effects)
}

#[test]
fn an_eight_bit_accumulator_keeps_its_high_byte() {
    let mut m = Machine::default();
    m.set(A, 0x12ff);
    m.set(CARRY, 1);
    // adc #$01 with the carry: $ff + 1 + 1.
    run(&mut m, &[0x69, 0x01], M | X);
    assert_eq!((m.get(A), m.get(CARRY), m.get(ZERO)), (0x1201, 1, 0));
    // The same in 16 bits: no carry out.
    m.set(A, 0x12ff);
    run(&mut m, &[0x69, 0x01, 0x00], 0);
    assert_eq!((m.get(A), m.get(CARRY)), (0x1301, 0));
}

#[test]
fn subtraction_borrows_when_the_carry_is_clear() {
    let mut m = Machine::default();
    m.set(A, 0x0005);
    m.set(CARRY, 0);
    run(&mut m, &[0xe9, 0x05, 0x00], 0);
    assert_eq!((m.get(A), m.get(CARRY), m.get(NEGATIVE)), (0xffff, 0, 1));
    m.set(A, 0x8000);
    m.set(CARRY, 1);
    run(&mut m, &[0xe9, 0x01, 0x00], 0);
    assert_eq!((m.get(A), m.get(CARRY), m.get(OVERFLOW)), (0x7fff, 1, 1));
}

#[test]
fn narrow_index_registers_have_a_zero_high_byte() {
    let mut m = Machine::default();
    m.set(INDEX_X, 0x1234);
    m.set(INDEX_Y, 0x5678);
    run(&mut m, &[0xe2, 0x11], 0); // sep #$11
    assert_eq!(
        (m.get(INDEX_X), m.get(INDEX_Y), m.get(CARRY)),
        (0x34, 0x78, 1)
    );
    m.set(INDEX_X, 0xff);
    run(&mut m, &[0xe8], X); // inx
    assert_eq!((m.get(INDEX_X), m.get(ZERO)), (0, 1));
}

#[test]
fn status_saved_and_restored_brings_the_widths_with_it() {
    let mut m = Machine::default();
    m.set(S, 0x1fff);
    m.set_status(0x81);
    run(&mut m, &[0x08], M); // php
    assert_eq!((m.load(0x1fff, 8), m.get(S)), (0xa1, 0x1ffe));
    m.set_status(0);
    m.set(INDEX_X, 0x1234);
    m.store(0x1fff, 0x91, 8);
    run(&mut m, &[0x28], 0); // plp: X was set
    assert_eq!((m.status(), m.get(INDEX_X), m.get(S)), (0x81, 0x34, 0x1fff));
}

#[test]
fn pointers_are_followed_in_their_bank() {
    let mut m = Machine::default();
    m.set(D, 0x100);
    m.set(DB, 0x7e_0000);
    m.set(INDEX_Y, 4);
    m.store(0x110, 0x7f_2000, 24);
    m.store(0x7e_2004, 0x1111, 16);
    m.store(0x7f_2004, 0x2222, 16);
    run(&mut m, &[0xb1, 0x10], 0); // lda ($10),y
    assert_eq!(m.get(A), 0x1111);
    run(&mut m, &[0xb7, 0x10], 0); // lda [$10],y
    assert_eq!(m.get(A), 0x2222);
    m.set(A, 0x3333);
    run(&mut m, &[0x87, 0x10], 0); // sta [$10]
    assert_eq!(m.load(0x7f_2000, 16), 0x3333);
}

#[test]
fn a_bank_is_pushed_and_pulled_as_one_byte() {
    let mut m = Machine::default();
    m.set(S, 0x1fff);
    m.set(DB, 0x7e_0000);
    run(&mut m, &[0x8b], 0); // phb
    run(&mut m, &[0x4b], 0); // phk
    assert_eq!((m.load(0x1ffe, 16), m.get(S)), (0x7ec0, 0x1ffd));
    run(&mut m, &[0xab], 0); // plb
    assert_eq!((m.get(DB), m.get(NEGATIVE)), (0xc0_0000, 1));
}

#[test]
fn calls_jumps_and_returns_name_their_targets() {
    let mut m = Machine::default();
    m.set(INDEX_X, 2);
    m.store(0xc0_9002, 0x9100, 16);
    assert_eq!(run(&mut m, &[0x7c, 0x00, 0x90], 0), Some(0xc0_9100));
    assert_eq!(run(&mut m, &[0xfc, 0x00, 0x90], 0), Some(0xc0_9100));
    assert_eq!(run(&mut m, &[0x22, 0x00, 0x90, 0x00], 0), Some(0xc0_9000));
    m.set(S, 0x1ffc);
    m.store(0x1ffd, 0x7e_ffff, 24);
    assert_eq!(run(&mut m, &[0x6b], 0), Some(0x7e_0000)); // rtl
    assert_eq!(m.get(S), 0x1fff);
}

#[test]
fn what_is_not_modelled_says_what_it_changes() {
    for (bytes, state) in [(&[0x69, 0x01][..], M | DECIMAL), (&[0x54, 0x7f, 0x7e], 0)] {
        let ir = lifted(0xc0_8000, bytes, state);
        assert_eq!(ir.status, LiftStatus::Partial);
        assert!(
            matches!(&ir.effects[..], [Effect::BoundedOpaque { registers, .. }]
            if registers.iter().any(|root| root == A))
        );
    }
    assert_eq!(lifted(0xc0_8000, &[0, 0], 0).status, LiftStatus::Opaque);
}

/// Compare the lift with recorded processor states: one case a line, as
/// `docs/snes.md` describes. The vectors are not part of the repository.
#[test]
#[ignore = "needs ZWORD_65816_VECTORS"]
fn the_lift_agrees_with_recorded_processor_states() {
    let path = std::env::var("ZWORD_65816_VECTORS").expect("ZWORD_65816_VECTORS");
    let text = std::fs::read_to_string(path).expect("vectors");
    let (mut checked, mut skipped, mut failures) = (0, 0, Vec::new());
    for line in text.lines() {
        let fields: Vec<&str> = line.split('|').collect();
        let numbers = |text: &str| -> Vec<u64> {
            text.split(' ')
                .map(|n| u64::from_str_radix(n, 16).expect("hex"))
                .collect()
        };
        let ram = |text: &str| -> Vec<(u64, u8)> {
            text.split(',')
                .filter_map(|cell| cell.split_once(':'))
                .map(|(address, value)| {
                    (
                        u64::from_str_radix(address, 16).expect("hex"),
                        u8::from_str_radix(value, 16).expect("hex"),
                    )
                })
                .collect()
        };
        let load = |state: &[u64]| {
            let mut m = Machine::default();
            for (root, index) in [(S, 3), (A, 4), (INDEX_X, 5), (INDEX_Y, 6), (D, 7)] {
                m.set(root, state[index]);
            }
            m.set(DB, state[8] << 16);
            m.set(EMULATION, state[9]);
            m.set_status(state[2] as u8);
            m
        };
        let (start, end) = (numbers(fields[1]), numbers(fields[3]));
        let mut m = load(&start);
        let mut wanted = load(&end);
        let cells = ram(fields[2]);
        // Two mirrors of one ROM byte that differ are not a ROM.
        let mut consistent = true;
        for &(address, value) in &cells {
            let old = m.memory.insert(canonical(address), value);
            consistent &= old.is_none_or(|old| old == value);
        }
        wanted.memory = m.memory.clone();
        for (address, value) in ram(fields[4]) {
            wanted.memory.insert(canonical(address), value);
        }
        let at = |offset: u64| {
            let address = start[0] << 16 | (start[1] + offset) & 0xffff;
            cells
                .iter()
                .find(|cell| cell.0 == address)
                .map_or(0, |cell| cell.1)
        };
        let code: Vec<u8> = (0..4).map(at).collect();
        let address = start[0] << 16 | start[1];
        let state = start[2] as u8;
        let ir = lifted(address, &code, state & crate::w65816::STATE);
        let (s, d) = (start[3], start[7]);
        // The limits the module states, and operands at the end of bank 0.
        let bank_end = s < 0x10 || s > 0xfe00 || d > 0xfe00;
        let wraps = cells.iter().any(|cell| cell.0 == 0xffff || cell.0 == 0);
        let modelled = ir
            .effects
            .iter()
            .all(|effect| !matches!(effect, Effect::Opaque { .. } | Effect::BoundedOpaque { .. }));
        // An index that leaves its bank, or the mirror its operand names.
        let instruction =
            crate::w65816::decode(address, &code, Some(state), Mapping::HiRom).expect("decoded");
        let operand = u64::from(instruction.operand);
        let leaves = match instruction.mode {
            Mode::LongX => {
                canonical(operand + start[5]) != canonical(u64::from(canonical(operand)) + start[5])
            }
            Mode::AbsXInd => operand + start[5] > 0xfffe,
            _ => false,
        };
        if !consistent || bank_end || wraps || leaves || !modelled {
            skipped += 1;
            continue;
        }
        let next = m.step(&ir.effects);
        let call = ir
            .effects
            .iter()
            .any(|effect| matches!(effect, Effect::Call { .. }));
        if call {
            // The push of the return address is the call's own.
            wanted.set(S, s);
            wanted.memory = m.memory.clone();
        }
        if fields[0] == "40" {
            // `rti` restores the status, which the lift leaves out.
            let status = m.status();
            wanted.set_status(status);
            wanted.set(INDEX_X, m.get(INDEX_X));
            wanted.set(INDEX_Y, m.get(INDEX_Y));
        }
        let wanted_next = end[0] << 16 | end[1];
        let following = start[0] << 16 | (start[1] + u64::from(ir.size)) & 0xffff;
        let next = next.unwrap_or(following);
        checked += 1;
        if canonical(next) != canonical(wanted_next)
            || m.status() != wanted.status()
            || m.registers != wanted.registers
            || m.memory != wanted.memory
        {
            failures.push(line);
        }
    }
    let mut by_opcode = BTreeMap::<&str, usize>::new();
    for line in &failures {
        *by_opcode.entry(&line[..2]).or_default() += 1;
    }
    println!("checked {checked}, skipped {skipped}, failed {by_opcode:?}");
    assert!(
        checked > 0 && failures.is_empty(),
        "{:#?}",
        &failures[..failures.len().min(5)]
    );
}
