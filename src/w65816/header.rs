//! The internal header of a Super Nintendo cartridge ROM: which file it is,
//! how it is mapped, and its interrupt vectors.
//!
//! The header has no magic number. A candidate is accepted on its own
//! evidence: the checksum and its complement add up to $FFFF, the map mode
//! byte names the mapping the header was found under, and the reset vector
//! points into ROM. Two of the three with a valid map mode are needed.

use super::Mapping;

/// The header's address in bank $00 (cartridge, title, checksum).
const HEADER: u32 = 0x00_ffc0;
/// Bytes a copier device puts before the ROM.
pub(crate) const COPIER_HEADER_BYTES: usize = 512;
pub(crate) const MAX_ROM_BYTES: usize = 8 * 1024 * 1024;
const MIN_ROM_BYTES: usize = 0x8000;

/// The interrupt vectors read as entry points: name and address in bank
/// $00. The reset vector is an emulation-mode vector; games run the rest in
/// native mode.
pub(crate) const VECTORS: [(&str, u32); 6] = [
    ("reset", 0xfffc),
    ("nmi", 0xffea),
    ("irq", 0xffee),
    ("cop", 0xffe4),
    ("brk", 0xffe6),
    ("abort", 0xffe8),
];

#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Header {
    pub mapping: Mapping,
    /// Length of a copier header before the ROM.
    pub rom_start: usize,
    /// Offset of the header in the ROM.
    pub offset: usize,
    pub title: Vec<u8>,
    pub map_mode: u8,
    pub cartridge_type: u8,
    pub rom_size: u8,
    pub ram_size: u8,
    pub region: u8,
    pub revision: u8,
    pub complement: u16,
    pub checksum: u16,
    /// The sum of the ROM's bytes as the header defines it.
    pub computed_checksum: u16,
    score: u32,
}

impl Header {
    pub(crate) fn checksum_pair_valid(&self) -> bool {
        self.checksum ^ self.complement == 0xffff
    }
}

fn word(rom: &[u8], at: usize) -> Option<u16> {
    Some(u16::from_le_bytes([*rom.get(at)?, *rom.get(at + 1)?]))
}

/// The sum of all bytes, with a ROM whose size is not a power of two
/// completed by repeating its last part, as the cartridge's address
/// decoding does.
fn checksum(rom: &[u8]) -> u16 {
    fn sum(bytes: &[u8]) -> u32 {
        bytes
            .iter()
            .fold(0_u32, |sum, byte| sum.wrapping_add(u32::from(*byte)))
    }
    /// The sum of `bytes` repeated to fill `size`, a power of two.
    fn filled(bytes: &[u8], size: usize) -> u32 {
        if bytes.is_empty() || size == 0 {
            return 0;
        }
        if bytes.len() >= size {
            return sum(&bytes[..size]);
        }
        let half = size / 2;
        if bytes.len() <= half {
            filled(bytes, half).wrapping_mul(2)
        } else {
            sum(&bytes[..half]).wrapping_add(filled(&bytes[half..], half))
        }
    }
    filled(rom, rom.len().next_power_of_two()) as u16
}

/// The mapping a map mode byte names, whatever its speed bit.
fn mapping_of(map_mode: u8) -> Option<Mapping> {
    match map_mode & 0xef {
        // $23: LoROM with the SA-1 coprocessor's bank registers at reset.
        0x20 | 0x22 | 0x23 => Some(Mapping::LoRom),
        0x21 | 0x2a => Some(Mapping::HiRom),
        0x25 => Some(Mapping::ExHiRom),
        _ => None,
    }
}

/// Read the header `rom` would have under `mapping`; `None` without a reset
/// vector into the ROM. How much of a header it is, the score says.
fn read(rom: &[u8], rom_start: usize, mapping: Mapping) -> Option<Header> {
    let at = |address: u32| {
        mapping
            .canonical(address)
            .map(|canonical| mapping.rom_offset(canonical) as usize)
    };
    let offset = at(HEADER)?;
    let field = rom.get(offset..offset + 0x40)?;
    let mut header = Header {
        mapping,
        rom_start,
        offset,
        title: field[..21].to_vec(),
        map_mode: field[0x15],
        cartridge_type: field[0x16],
        rom_size: field[0x17],
        ram_size: field[0x18],
        region: field[0x19],
        revision: field[0x1b],
        complement: word(field, 0x1c)?,
        checksum: word(field, 0x1e)?,
        computed_checksum: 0,
        score: 0,
    };
    let reset = u32::from(word(rom, at(0xfffc)?)?);
    // $FFFF is what erased or filled ROM reads as.
    let reset_in_rom =
        (0x8000..0xffff).contains(&reset) && at(reset).is_some_and(|offset| offset < rom.len());
    header.score = 2 * u32::from(header.checksum_pair_valid())
        + 2 * u32::from(mapping_of(header.map_mode) == Some(mapping))
        + u32::from(reset_in_rom)
        + u32::from((5..=13).contains(&header.rom_size));
    reset_in_rom.then_some(header)
}

/// The header of a Super Nintendo ROM, or `None` when no candidate has
/// enough evidence.
pub(crate) fn find(bytes: &[u8]) -> Option<Header> {
    let best = candidates(bytes).max_by_key(|header| header.score)?;
    // Without a user's word for it, both the checksum pair and the map mode
    // must hold.
    (best.checksum_pair_valid() && mapping_of(best.map_mode) == Some(best.mapping))
        .then(|| complete(bytes, best))
}

/// The header read under a mapping the user named.
pub(crate) fn find_as(bytes: &[u8], mapping: Mapping) -> Option<Header> {
    candidates(bytes)
        .filter(|header| header.mapping == mapping)
        .max_by_key(|header| header.score)
        .map(|header| complete(bytes, header))
}

fn candidates(bytes: &[u8]) -> impl Iterator<Item = Header> {
    let start = if bytes.len() % 1024 == COPIER_HEADER_BYTES {
        COPIER_HEADER_BYTES
    } else {
        0
    };
    let rom =
        Some(&bytes[start..]).filter(|rom| (MIN_ROM_BYTES..=MAX_ROM_BYTES).contains(&rom.len()));
    rom.into_iter().flat_map(move |rom| {
        [Mapping::LoRom, Mapping::HiRom, Mapping::ExHiRom]
            .into_iter()
            .filter_map(move |mapping| read(rom, start, mapping))
    })
}

fn complete(bytes: &[u8], mut header: Header) -> Header {
    header.computed_checksum = checksum(&bytes[header.rom_start..]);
    header
}

/// One part of the ROM as it is mapped: canonical address, ROM offset and
/// size.
pub(crate) fn segments(mapping: Mapping, rom_size: u32) -> Vec<(u32, u32, u32)> {
    match mapping {
        Mapping::LoRom => (0..rom_size.div_ceil(0x8000).min(0x80))
            // $7E and $7F are work RAM, but $FE and $FF are ROM.
            .map(|bank| {
                let offset = bank * 0x8000;
                (
                    (0x80 | bank) << 16 | 0x8000,
                    offset,
                    (rom_size - offset).min(0x8000),
                )
            })
            .collect(),
        Mapping::HiRom | Mapping::ExHiRom => {
            let first = rom_size.min(0x40_0000);
            let mut parts = vec![(0xc0_0000, 0, first)];
            if mapping == Mapping::ExHiRom && rom_size > first {
                // Up to bank $7D; $7E and $7F are work RAM.
                parts.push((0x40_0000, first, (rom_size - first).min(0x3e_0000)));
            }
            parts
        }
    }
}
