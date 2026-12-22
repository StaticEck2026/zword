//! What a 65816 function leaves for its caller: the plan the builder
//! observes. The text is checked end to end in `tests/snes.rs`.

use super::*;
use crate::analysis::{Block, InstructionRecord};
use crate::decompile::ssa_build::tests::function;
use crate::ir::{CallConvention, IrBlock};
use crate::w65816::{M, X};

/// Lifted blocks. A block is its address, its code, the
/// status bits it is decoded under and its successors.
fn lifted(blocks: &[(u64, &[u8], u8, &[u64])]) -> FunctionIr {
    let mut ir = function(
        blocks
            .iter()
            .map(|&(start, code, state, successors)| {
                let mut instructions = Vec::new();
                let mut offset = 0;
                while offset < code.len() {
                    let address = start + offset as u64;
                    let decoded = crate::w65816::decode(
                        address,
                        &code[offset..],
                        Some(state),
                        Mapping::HiRom,
                    )
                    .unwrap_or_else(|| panic!("undecodable at {address:#x}"));
                    let size = usize::from(decoded.len);
                    instructions.push(InstructionRecord {
                        address,
                        size: size as u32,
                        bytes: crate::analysis::RecordBytes::new(&code[offset..offset + size]),
                        text: decoded.to_string(),
                        flow: "next".into(),
                        successors: smallvec::SmallVec::new(),
                        thumb_it: None,
                        jump_table: None,
                        go_call: None,
                        pe_import: None,
                        xbe_kernel_import: None,
                    });
                    offset += size;
                }
                let block = Block {
                    start,
                    instructions,
                    successors: smallvec::SmallVec::new(),
                };
                IrBlock {
                    start,
                    successors: successors.to_vec(),
                    instructions: crate::w65816_ir::lift_block(
                        &block,
                        Mapping::HiRom,
                        Some(CallConvention::W65816),
                    ),
                }
            })
            .collect(),
    );
    ir.entry = blocks[0].0;
    ir
}

fn left(blocks: &[(u64, &[u8], u8, &[u64])]) -> Plan {
    plan(&lifted(blocks), Mapping::HiRom)
}

const START: u64 = 0xc0_8000;

#[test]
fn a_written_index_register_is_left_and_a_restored_one_is_not() {
    // ldx #$0001; rts
    assert_eq!(
        left(&[(START, &[0xa2, 1, 0, 0x60], 0, &[])]),
        Plan::from([(START + 3, vec![INDEX_X])])
    );
    // phx; ldx #$0001; plx; rts
    assert!(left(&[(START, &[0xda, 0xa2, 1, 0, 0xfa, 0x60], 0, &[])]).is_empty());
    // phx; phy; plx; ply; rts: exchanged.
    assert_eq!(
        left(&[(START, &[0xda, 0x5a, 0xfa, 0x7a, 0x60], 0, &[])]),
        Plan::from([(START + 4, vec![INDEX_X, INDEX_Y])])
    );
    // The same with 8-bit registers, saved in A on the way: pha; txa; pha;
    // ldx #$01; pla; tax; pla; rts
    let code = [0x48, 0x8a, 0x48, 0xa2, 1, 0x68, 0xaa, 0x68, 0x60];
    assert!(left(&[(START, &code, M | X, &[])]).is_empty());
}

#[test]
fn the_bank_and_the_direct_page_are_followed_through_the_stack() {
    // phb; phk; plb; plb; rtl
    assert!(left(&[(START, &[0x8b, 0x4b, 0xab, 0xab, 0x6b], 0, &[])]).is_empty());
    // phk; plb; rtl
    assert_eq!(
        left(&[(START, &[0x4b, 0xab, 0x6b], 0, &[])]),
        Plan::from([(START + 2, vec![DB])])
    );
    // phd; lda #$0100; tcd; pld; rts
    assert!(left(&[(START, &[0x0b, 0xa9, 0, 1, 0x5b, 0x2b, 0x60], 0, &[])]).is_empty());
    // A store over the saved byte: phx; sta $01,s; plx; rts
    assert_eq!(
        left(&[(START, &[0xda, 0x83, 1, 0xfa, 0x60], 0, &[])]),
        Plan::from([(START + 4, vec![INDEX_X])])
    );
}

#[test]
fn a_carry_set_on_purpose_is_left_on_any_path() {
    // beq +2; clc; rts / sec; rts
    let plan = left(&[
        (START, &[0xf0, 2], 0, &[START + 2, START + 4]),
        (START + 2, &[0x18, 0x60], 0, &[]),
        (START + 4, &[0x38, 0x60], 0, &[]),
    ]);
    assert_eq!(
        plan,
        Plan::from([(START + 3, vec![CARRY]), (START + 5, vec![CARRY])])
    );
    // clc; adc #$0001; rts: the carry was for the addition.
    assert!(left(&[(START, &[0x18, 0x69, 1, 0, 0x60], 0, &[])]).is_empty());
}

#[test]
fn a_call_answers_for_its_own_results() {
    // ldx #$0001; jsr $9000; rts
    assert!(left(&[(START, &[0xa2, 1, 0, 0x20, 0, 0x90, 0x60], 0, &[])]).is_empty());
    // A loop that writes X on its way round: rts / inx; bra
    let plan = left(&[
        (START, &[0xf0, 1], 0, &[START + 2, START + 3]),
        (START + 2, &[0x60], 0, &[]),
        (START + 3, &[0xe8, 0x80, 0xfa], 0, &[START]),
    ]);
    assert_eq!(plan, Plan::from([(START + 2, vec![INDEX_X])]));
}

#[test]
fn a_callee_that_saves_a_register_hands_it_back() {
    let kept = |blocks: &[(u64, &[u8], u8, &[u64])]| kept(&lifted(blocks), Mapping::HiRom);
    // phx; ldx #$0001; plx; rts
    assert_eq!(
        kept(&[(START, &[0xda, 0xa2, 1, 0, 0xfa, 0x60], 0, &[])]),
        [A, INDEX_X, INDEX_Y]
    );
    // An 8-bit pha and pla leave the high byte alone: pha; lda #$01; pla; rts
    assert_eq!(
        kept(&[(START, &[0x48, 0xa9, 1, 0x68, 0x60], M, &[])]),
        [A, INDEX_X, INDEX_Y]
    );
    // phx; jsr $9000; plx; rts: the call may change A and Y.
    assert_eq!(
        kept(&[(START, &[0xda, 0x20, 0, 0x90, 0xfa, 0x60], 0, &[])]),
        [INDEX_X]
    );
    // A path that does not return shows nothing: jmp ($1234)
    assert!(kept(&[(START, &[0x6c, 0x34, 0x12], 0, &[])]).is_empty());
}
