use super::trace::{Origin, Rom, Trace};
use super::*;

fn text(address: u64, bytes: &[u8], state: u8) -> String {
    decode(address, bytes, Some(state), Mapping::HiRom)
        .unwrap()
        .to_string()
}

#[test]
fn every_mode_prints_and_has_its_length() {
    let a16 = X;
    for (bytes, state, expected) in [
        (&[0xa9, 0x34, 0x12][..], a16, "lda #$1234 ; a16"),
        (&[0xa9, 0x34], M, "lda #$34 ; a8"),
        (&[0xa2, 0x34, 0x12], M, "ldx #$1234 ; x16"),
        (&[0xa0, 0x34], X, "ldy #$34 ; x8"),
        (&[0xc2, 0x30], M | X, "rep #$30"),
        (&[0x0a], M, "asl a ; a8"),
        (&[0xa5, 0x12], 0, "lda $12 ; a16"),
        (&[0xb6, 0x12], 0, "ldx $12,y ; x16"),
        (&[0xa1, 0x12], 0, "lda ($12,x) ; a16"),
        (&[0xb1, 0x12], 0, "lda ($12),y ; a16"),
        (&[0xb2, 0x12], 0, "lda ($12) ; a16"),
        (&[0xa7, 0x12], 0, "lda [$12] ; a16"),
        (&[0xb7, 0x12], 0, "lda [$12],y ; a16"),
        (&[0xa3, 0x01], 0, "lda $01,s ; a16"),
        (&[0xb3, 0x01], 0, "lda ($01,s),y ; a16"),
        (&[0x9d, 0x00, 0x21], M, "sta $2100,x ; a8"),
        (&[0x8f, 0x56, 0x34, 0x7e], M, "sta $7e3456 ; a8"),
        (&[0xbf, 0x56, 0x34, 0xc1], 0, "lda $c13456,x ; a16"),
        (&[0x54, 0x7e, 0xc1], 0, "mvn $c1,$7e ; x16"),
        (&[0xf4, 0x34, 0x12], 0, "pea #$1234"),
        (&[0xd4, 0x10], 0, "pei ($10)"),
        (&[0x62, 0x00, 0x00], 0, "per $c01003"),
        (&[0x7c, 0x00, 0x20], 0, "jmp ($2000,x)"),
        (&[0xdc, 0x00, 0x20], 0, "jml [$2000]"),
        (&[0x69, 0x01, 0x00], DECIMAL, "adc #$0001 ; a16 decimal"),
        (&[0x08], M, "php ; a8 x16"),
    ] {
        assert_eq!(text(0xc0_1000, bytes, state), expected);
        let hex: String = bytes.iter().map(|byte| format!("{byte:02x}")).collect();
        let saved = record_instruction(0xc0_1000, &hex, expected, Mapping::HiRom).unwrap();
        assert_eq!(saved.to_string(), expected, "a record decodes to itself");
        assert_eq!(usize::from(saved.len), bytes.len());
    }
    assert!(decode(0xc0_1000, &[0xa9, 0x34], Some(0), Mapping::HiRom).is_none());
    assert!(std::mem::size_of::<Compact>() <= 56);
}

#[test]
fn transfers_name_canonical_targets_and_wrap_in_their_bank() {
    let target = |address, bytes: &[u8], mapping| {
        decode(address, bytes, Some(0), mapping)
            .unwrap()
            .target
            .unwrap()
    };
    // bra -2, across the start of the bank.
    assert_eq!(target(0xc0_0000, &[0x80, 0xfc], Mapping::HiRom), 0xc0_fffe);
    assert_eq!(target(0xc0_1000, &[0xd0, 0x7f], Mapping::HiRom), 0xc0_1081);
    assert_eq!(
        target(0xc1_1000, &[0x20, 0x34, 0x12], Mapping::HiRom),
        0xc1_1234
    );
    // jsl $808000: the same ROM byte as $c08000 or, in LoROM, $008000.
    let jsl = [0x22, 0x00, 0x80, 0x80];
    assert_eq!(target(0xc1_1000, &jsl, Mapping::HiRom), 0xc0_8000);
    assert_eq!(target(0x81_9000, &jsl, Mapping::LoRom), 0x80_8000);
    // jsl into work RAM stays where it is.
    let ram = [0x22, 0x00, 0x80, 0x7e];
    assert_eq!(target(0xc1_1000, &ram, Mapping::HiRom), 0x7e_8000);
}

#[test]
fn mappings_fold_mirrors_and_find_file_offsets() {
    let lo = Mapping::LoRom;
    assert_eq!(lo.canonical(0x00_8000), Some(0x80_8000));
    assert_eq!(lo.canonical(0x00_7fff), None);
    assert_eq!(lo.rom_offset(0x81_8001), 0x8001);
    let hi = Mapping::HiRom;
    assert_eq!(hi.canonical(0x00_ffc0), Some(0xc0_ffc0));
    assert_eq!(hi.canonical(0x41_1234), Some(0xc1_1234));
    assert_eq!(hi.canonical(0x7e_8000), None);
    assert_eq!(hi.rom_offset(0xc1_1234), 0x1_1234);
    let ex = Mapping::ExHiRom;
    assert_eq!(ex.canonical(0x00_ffc0), Some(0x40_ffc0));
    assert_eq!(ex.rom_offset(0x40_ffc0), 0x40_ffc0);
    assert_eq!(ex.rom_offset(0xc0_ffc0), 0xffc0);
}

/// A ROM of one 64 KiB HiROM bank with `parts` written at bank offsets.
fn rom(parts: &[(usize, &[u8])]) -> Rom {
    let mut bytes = vec![0; 0x1_0000];
    for (offset, part) in parts {
        bytes[*offset..offset + part.len()].copy_from_slice(part);
    }
    Rom::new(Mapping::HiRom, vec![(0xc0_0000, bytes)])
}

#[test]
fn widths_flow_through_calls_and_saved_status() {
    let rom = rom(&[
        (
            0x8000,
            &[
                0x18, 0xfb, // clc; xce
                0x20, 0x00, 0x90, // jsr $9000: returns with 16-bit registers
                0xa9, 0x34, 0x12, // lda #$1234
                0x08, 0xe2, 0x20, // php; sep #$20
                0xa9, 0x01, // lda #$01
                0x28, // plp
                0xa2, 0x34, 0x12, // ldx #$1234
                0x60, // rts
            ],
        ),
        (0x9000, &[0xc2, 0x30, 0x60]), // rep #$30; rts
    ]);
    let trace = Trace::of(&rom, &[0xc0_8000]);
    assert_eq!(trace.state(0xc0_8002), Some(M | X));
    assert_eq!(trace.site(0xc0_8005).unwrap().len, 3);
    assert_eq!(trace.site(0xc0_800b).unwrap().len, 2);
    assert_eq!(trace.site(0xc0_800e).unwrap().len, 3);
    assert_eq!(trace.starts[&0xc0_9000].origin, Origin::Called(0xc0_8002));
    assert!(trace.invalid.is_empty());
    assert_eq!(trace.conflicts(), 0);
}

#[test]
fn a_function_called_in_two_states_is_marked_where_it_matters() {
    let rom = rom(&[
        (
            0x8000,
            // jsr $9000; rep #$20; jsr $9000; rts
            &[0x20, 0x00, 0x90, 0xc2, 0x20, 0x20, 0x00, 0x90, 0x60],
        ),
        (0x9000, &[0x48, 0xe8, 0x68, 0x60]), // pha; inx; pla; rts
    ]);
    let trace = Trace::of(&rom, &[0xc0_8000]);
    assert!(trace.site(0xc0_9000).unwrap().conflict);
    assert!(!trace.site(0xc0_9001).unwrap().conflict);
    assert_eq!(trace.conflicts(), 2);
}

#[test]
fn a_table_ends_at_its_first_target() {
    let rom = rom(&[
        (
            0x8000,
            &[0x7c, 0x03, 0x80, 0x09, 0x80, 0x0a, 0x80, 0x0b, 0x80],
        ),
        (0x8009, &[0x60, 0x60, 0x60]),
    ]);
    let trace = Trace::of(&rom, &[0xc0_8000]);
    let table = &trace.tables[&0xc0_8000];
    assert_eq!(table.address, 0xc0_8003);
    assert_eq!(table.targets, [0xc0_8009, 0xc0_800a, 0xc0_800b]);
    assert_eq!(trace.starts[&0xc0_800a].origin, Origin::Table(0xc0_8005));
}

#[test]
fn code_jumped_to_before_every_start_of_its_bank_is_a_function() {
    let rom = rom(&[
        (0x8000, &[0x60]),             // rts
        (0x9000, &[0x4c, 0x00, 0x80]), // jmp $8000
        (0x9010, &[0x4c, 0x20, 0x90]), // jmp $9020: after a start
        (0x9020, &[0x60]),
    ]);
    let trace = Trace::of(&rom, &[0xc0_9000, 0xc0_9010]);
    assert_eq!(trace.starts[&0xc0_8000].origin, Origin::Jumped(0xc0_9000));
    assert_eq!(trace.starts.len(), 3);
}

#[test]
fn an_address_nothing_calls_gets_the_state_that_reads_as_code() {
    // lda #$0012; rts reads as lda #$12; brk in 8 bits.
    let rom = rom(&[(0x8000, &[0xa9, 0x12, 0x00, 0x60])]);
    let trace = Trace::from_address(&rom, 0xc0_8000);
    assert_eq!(trace.state(0xc0_8000).unwrap() & M, 0);
    assert!(trace.starts[&0xc0_8000].assumed);
    // rep #$30 first: nothing depends on the state it is entered in.
    let rom = self::rom(&[(0x8000, &[0xc2, 0x30, 0xa9, 0x12, 0x00, 0x60])]);
    let trace = Trace::from_address(&rom, 0xc0_8000);
    assert!(!trace.starts[&0xc0_8000].assumed);
}

#[test]
fn headers_are_found_by_checksum_and_map_mode() {
    let build = |size: usize, header: usize, mode: u8| {
        let mut rom = vec![0xea_u8; size];
        rom[header..header + 21].copy_from_slice(b"ZWORD TEST IMAGE     ");
        rom[header + 0x15] = mode;
        rom[header + 0x17] = 6;
        rom[header + 0x1c..header + 0x20].copy_from_slice(&[0xff, 0xff, 0, 0]);
        rom[header + 0x3c..header + 0x3e].copy_from_slice(&[0x00, 0x80]);
        let sum = rom
            .iter()
            .fold(0_u16, |sum, byte| sum.wrapping_add(u16::from(*byte)));
        rom[header + 0x1c..header + 0x1e].copy_from_slice(&(!sum).to_le_bytes());
        rom[header + 0x1e..header + 0x20].copy_from_slice(&sum.to_le_bytes());
        rom
    };
    let lorom = build(0x1_0000, 0x7fc0, 0x20);
    let found = header::find(&lorom).unwrap();
    assert_eq!(found.mapping, Mapping::LoRom);
    assert_eq!(found.checksum, found.computed_checksum);
    assert_eq!(header::segments(Mapping::LoRom, 0x1_0000).len(), 2);

    let hirom = build(0x1_0000, 0xffc0, 0x31);
    assert_eq!(header::find(&hirom).unwrap().mapping, Mapping::HiRom);
    // A 512-byte copier header moves everything.
    let mut copied = vec![0; 512];
    copied.extend(&hirom);
    assert_eq!(header::find(&copied).unwrap().rom_start, 512);
    // A changed checksum pair is no longer evidence, unless the user says.
    let mut broken = hirom.clone();
    broken[0xffdc] ^= 1;
    assert!(header::find(&broken).is_none());
    assert!(header::find_as(&broken, Mapping::HiRom).is_some());
    assert!(header::find(&[0; 0x1_0000]).is_none());
}
