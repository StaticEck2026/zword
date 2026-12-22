//! WDC 65C816 code in Super Nintendo (SNES, Super Famicom) cartridge ROMs:
//! architectures `w65816_lorom`, `w65816_hirom` and `w65816_exhirom`, which
//! differ in how the cartridge maps the ROM into the 24-bit address space.
//!
//! **Addresses.** A ROM byte answers at several bank numbers. Zword maps
//! each byte once, at one canonical address ([`Mapping::canonical`]), and
//! folds the targets of `jsl` and `jml` onto it.
//!
//! **Register widths.** The length of an immediate operand, and what most
//! instructions do, depend on two processor status bits that `rep`, `sep`,
//! `plp` and `xce` change at run time: M (accumulator and memory) and X
//! (index registers). The bytes at an address do not say what they are. So
//! `trace` follows the code of the whole ROM from its vectors, through
//! calls and returns, and records the widths each instruction is reached
//! with. Decoding consults that record.
//!
//! The text of an instruction carries what it was decoded under, as an
//! assembler comment (`lda #$1234 ; a16`), so a saved graph can be lifted
//! without the ROM.

use std::fmt;

use iced_x86::FlowControl;

#[path = "w65816/header.rs"]
pub(crate) mod header;
#[path = "w65816/trace.rs"]
pub(crate) mod trace;

pub(crate) use trace::Trace;

pub(crate) const LOROM_ARCHITECTURE: &str = "w65816_lorom";
pub(crate) const HIROM_ARCHITECTURE: &str = "w65816_hirom";
pub(crate) const EXHIROM_ARCHITECTURE: &str = "w65816_exhirom";

pub(crate) const MAX_INSTRUCTION_BYTES: usize = 4;
/// One past the highest address.
pub(crate) const ADDRESS_SPACE_END: u64 = 1 << 24;

/// How a cartridge maps its ROM.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Mapping {
    /// 32 KiB of ROM per bank, at $8000-$FFFF.
    LoRom,
    /// 64 KiB of ROM per bank at $C0-$FF; the upper halves again at
    /// $00-$3F and $80-$BF.
    HiRom,
    /// HiROM whose bytes past 4 MiB are at banks $40-$7D (and, upper halves,
    /// $00-$3F).
    ExHiRom,
}

impl Mapping {
    pub(crate) fn for_architecture(architecture: &str) -> Option<Self> {
        match architecture {
            LOROM_ARCHITECTURE => Some(Self::LoRom),
            HIROM_ARCHITECTURE => Some(Self::HiRom),
            EXHIROM_ARCHITECTURE => Some(Self::ExHiRom),
            _ => None,
        }
    }

    pub(crate) fn architecture(self) -> &'static str {
        match self {
            Self::LoRom => LOROM_ARCHITECTURE,
            Self::HiRom => HIROM_ARCHITECTURE,
            Self::ExHiRom => EXHIROM_ARCHITECTURE,
        }
    }

    pub(crate) fn name(self) -> &'static str {
        match self {
            Self::LoRom => "lorom",
            Self::HiRom => "hirom",
            Self::ExHiRom => "exhirom",
        }
    }

    /// The address zword maps the ROM byte at `address` at, or `None` where
    /// the bus has work RAM, hardware registers or cartridge RAM. LoROM:
    /// banks $80-$FF. HiROM: $C0-$FF. ExHiROM: $C0-$FF, then $40-$7D.
    pub(crate) fn canonical(self, address: u32) -> Option<u32> {
        let (bank, offset) = (address >> 16 & 0xff, address & 0xffff);
        if matches!(bank, 0x7e | 0x7f) {
            return None;
        }
        let bank = match self {
            Self::LoRom if offset >= 0x8000 => bank | 0x80,
            Self::LoRom => return None,
            Self::HiRom if bank & 0x40 != 0 || offset >= 0x8000 => bank | 0xc0,
            Self::ExHiRom if bank & 0x40 != 0 => bank,
            Self::ExHiRom if offset >= 0x8000 && bank & 0x80 != 0 => bank | 0xc0,
            Self::ExHiRom if offset >= 0x8000 => bank | 0x40,
            Self::HiRom | Self::ExHiRom => return None,
        };
        Some(bank << 16 | offset)
    }

    /// The offset in the ROM of the byte at a canonical address.
    pub(crate) fn rom_offset(self, canonical: u32) -> u32 {
        match self {
            Self::LoRom => (canonical >> 16 & 0x7f) << 15 | canonical & 0x7fff,
            Self::HiRom => canonical & 0x3f_ffff,
            Self::ExHiRom if canonical >= 0xc0_0000 => canonical & 0x3f_ffff,
            Self::ExHiRom => 0x40_0000 | canonical & 0x3f_ffff,
        }
    }
}

pub(crate) fn is_w65816(architecture: &str) -> bool {
    Mapping::for_architecture(architecture).is_some()
}

/// Status register bits that change how an instruction reads.
pub(crate) const M: u8 = 0x20;
pub(crate) const X: u8 = 0x10;
pub(crate) const DECIMAL: u8 = 0x08;
/// The bits a decode depends on, as they are in the status register: set M
/// or X means 8 bits wide.
pub(crate) const STATE: u8 = M | X | DECIMAL;
/// After a reset: emulation mode, where both widths are 8 bits.
pub(crate) const RESET_STATE: u8 = M | X;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Mode {
    Implied,
    Accumulator,
    /// An immediate byte (`rep`, `sep`, `brk`, `cop`, `wdm`).
    Imm8,
    /// An immediate as wide as the accumulator.
    ImmA,
    /// An immediate as wide as the index registers.
    ImmX,
    Dp,
    DpX,
    DpY,
    /// `(dp)`
    DpInd,
    /// `(dp,x)`
    DpXInd,
    /// `(dp),y`
    DpIndY,
    /// `[dp]`
    DpLong,
    /// `[dp],y`
    DpLongY,
    /// `d,s`
    Stack,
    /// `(d,s),y`
    StackIndY,
    Abs,
    AbsX,
    AbsY,
    /// `(addr)`
    AbsInd,
    /// `(addr,x)`
    AbsXInd,
    /// `[addr]`
    AbsIndLong,
    Long,
    LongX,
    Rel8,
    Rel16,
    /// `mvn`/`mvp`: destination bank, then source bank.
    Move,
}

/// Which width an instruction's effect depends on.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Width {
    None,
    A,
    Index,
    Both,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Flow {
    Next,
    Branch,
    Conditional,
    Call,
    IndirectBranch,
    IndirectCall,
    Return,
    Trap,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Insn {
    pub mnemonic: &'static str,
    pub mode: Mode,
    pub address: u32,
    pub len: u8,
    /// The operand as encoded.
    pub operand: u32,
    pub flow: Flow,
    /// The canonical address of a direct transfer.
    pub target: Option<u32>,
    /// The status bits it was decoded under, when known.
    pub state: Option<u8>,
}

const fn op(mnemonic: &'static str, mode: Mode) -> (&'static str, Mode) {
    (mnemonic, mode)
}

/// Opcodes by first byte (W65C816S data sheet, table 5-4). All 256 are
/// assigned.
#[rustfmt::skip]
const OPCODES: [(&str, Mode); 256] = {
    use Mode::{
        Abs, AbsInd, AbsIndLong, AbsX, AbsXInd, AbsY, Accumulator, Dp, DpInd, DpIndY, DpLong,
        DpLongY, DpX, DpXInd, DpY, Imm8, ImmA, ImmX, Implied, Long, LongX, Move, Rel16, Rel8,
        Stack, StackIndY,
    };
    [
        op("brk", Imm8), op("ora", DpXInd), op("cop", Imm8), op("ora", Stack),
        op("tsb", Dp), op("ora", Dp), op("asl", Dp), op("ora", DpLong),
        op("php", Implied), op("ora", ImmA), op("asl", Accumulator), op("phd", Implied),
        op("tsb", Abs), op("ora", Abs), op("asl", Abs), op("ora", Long),
        op("bpl", Rel8), op("ora", DpIndY), op("ora", DpInd), op("ora", StackIndY),
        op("trb", Dp), op("ora", DpX), op("asl", DpX), op("ora", DpLongY),
        op("clc", Implied), op("ora", AbsY), op("inc", Accumulator), op("tcs", Implied),
        op("trb", Abs), op("ora", AbsX), op("asl", AbsX), op("ora", LongX),
        op("jsr", Abs), op("and", DpXInd), op("jsl", Long), op("and", Stack),
        op("bit", Dp), op("and", Dp), op("rol", Dp), op("and", DpLong),
        op("plp", Implied), op("and", ImmA), op("rol", Accumulator), op("pld", Implied),
        op("bit", Abs), op("and", Abs), op("rol", Abs), op("and", Long),
        op("bmi", Rel8), op("and", DpIndY), op("and", DpInd), op("and", StackIndY),
        op("bit", DpX), op("and", DpX), op("rol", DpX), op("and", DpLongY),
        op("sec", Implied), op("and", AbsY), op("dec", Accumulator), op("tsc", Implied),
        op("bit", AbsX), op("and", AbsX), op("rol", AbsX), op("and", LongX),
        op("rti", Implied), op("eor", DpXInd), op("wdm", Imm8), op("eor", Stack),
        op("mvp", Move), op("eor", Dp), op("lsr", Dp), op("eor", DpLong),
        op("pha", Implied), op("eor", ImmA), op("lsr", Accumulator), op("phk", Implied),
        op("jmp", Abs), op("eor", Abs), op("lsr", Abs), op("eor", Long),
        op("bvc", Rel8), op("eor", DpIndY), op("eor", DpInd), op("eor", StackIndY),
        op("mvn", Move), op("eor", DpX), op("lsr", DpX), op("eor", DpLongY),
        op("cli", Implied), op("eor", AbsY), op("phy", Implied), op("tcd", Implied),
        op("jml", Long), op("eor", AbsX), op("lsr", AbsX), op("eor", LongX),
        op("rts", Implied), op("adc", DpXInd), op("per", Rel16), op("adc", Stack),
        op("stz", Dp), op("adc", Dp), op("ror", Dp), op("adc", DpLong),
        op("pla", Implied), op("adc", ImmA), op("ror", Accumulator), op("rtl", Implied),
        op("jmp", AbsInd), op("adc", Abs), op("ror", Abs), op("adc", Long),
        op("bvs", Rel8), op("adc", DpIndY), op("adc", DpInd), op("adc", StackIndY),
        op("stz", DpX), op("adc", DpX), op("ror", DpX), op("adc", DpLongY),
        op("sei", Implied), op("adc", AbsY), op("ply", Implied), op("tdc", Implied),
        op("jmp", AbsXInd), op("adc", AbsX), op("ror", AbsX), op("adc", LongX),
        op("bra", Rel8), op("sta", DpXInd), op("brl", Rel16), op("sta", Stack),
        op("sty", Dp), op("sta", Dp), op("stx", Dp), op("sta", DpLong),
        op("dey", Implied), op("bit", ImmA), op("txa", Implied), op("phb", Implied),
        op("sty", Abs), op("sta", Abs), op("stx", Abs), op("sta", Long),
        op("bcc", Rel8), op("sta", DpIndY), op("sta", DpInd), op("sta", StackIndY),
        op("sty", DpX), op("sta", DpX), op("stx", DpY), op("sta", DpLongY),
        op("tya", Implied), op("sta", AbsY), op("txs", Implied), op("txy", Implied),
        op("stz", Abs), op("sta", AbsX), op("stz", AbsX), op("sta", LongX),
        op("ldy", ImmX), op("lda", DpXInd), op("ldx", ImmX), op("lda", Stack),
        op("ldy", Dp), op("lda", Dp), op("ldx", Dp), op("lda", DpLong),
        op("tay", Implied), op("lda", ImmA), op("tax", Implied), op("plb", Implied),
        op("ldy", Abs), op("lda", Abs), op("ldx", Abs), op("lda", Long),
        op("bcs", Rel8), op("lda", DpIndY), op("lda", DpInd), op("lda", StackIndY),
        op("ldy", DpX), op("lda", DpX), op("ldx", DpY), op("lda", DpLongY),
        op("clv", Implied), op("lda", AbsY), op("tsx", Implied), op("tyx", Implied),
        op("ldy", AbsX), op("lda", AbsX), op("ldx", AbsY), op("lda", LongX),
        op("cpy", ImmX), op("cmp", DpXInd), op("rep", Imm8), op("cmp", Stack),
        op("cpy", Dp), op("cmp", Dp), op("dec", Dp), op("cmp", DpLong),
        op("iny", Implied), op("cmp", ImmA), op("dex", Implied), op("wai", Implied),
        op("cpy", Abs), op("cmp", Abs), op("dec", Abs), op("cmp", Long),
        op("bne", Rel8), op("cmp", DpIndY), op("cmp", DpInd), op("cmp", StackIndY),
        op("pei", DpInd), op("cmp", DpX), op("dec", DpX), op("cmp", DpLongY),
        op("cld", Implied), op("cmp", AbsY), op("phx", Implied), op("stp", Implied),
        op("jml", AbsIndLong), op("cmp", AbsX), op("dec", AbsX), op("cmp", LongX),
        op("cpx", ImmX), op("sbc", DpXInd), op("sep", Imm8), op("sbc", Stack),
        op("cpx", Dp), op("sbc", Dp), op("inc", Dp), op("sbc", DpLong),
        op("inx", Implied), op("sbc", ImmA), op("nop", Implied), op("xba", Implied),
        op("cpx", Abs), op("sbc", Abs), op("inc", Abs), op("sbc", Long),
        op("beq", Rel8), op("sbc", DpIndY), op("sbc", DpInd), op("sbc", StackIndY),
        op("pea", Abs), op("sbc", DpX), op("inc", DpX), op("sbc", DpLongY),
        op("sed", Implied), op("sbc", AbsY), op("plx", Implied), op("xce", Implied),
        op("jsr", AbsXInd), op("sbc", AbsX), op("inc", AbsX), op("sbc", LongX),
    ]
};

/// The width an instruction of this mnemonic depends on.
pub(crate) fn width(mnemonic: &str) -> Width {
    match mnemonic {
        "ora" | "and" | "eor" | "adc" | "bit" | "sta" | "lda" | "cmp" | "sbc" | "asl" | "rol"
        | "lsr" | "ror" | "inc" | "dec" | "tsb" | "trb" | "stz" | "pha" | "pla" | "txa" | "tya" => {
            Width::A
        }
        "ldx" | "ldy" | "stx" | "sty" | "cpx" | "cpy" | "inx" | "iny" | "dex" | "dey" | "phx"
        | "phy" | "plx" | "ply" | "tax" | "tay" | "tsx" | "txy" | "tyx" | "mvn" | "mvp" => {
            Width::Index
        }
        "php" | "plp" => Width::Both,
        _ => Width::None,
    }
}

fn wrap(address: u32, offset: u32) -> u32 {
    address & 0xff_0000 | (address.wrapping_add(offset) & 0xffff)
}

/// Decode the instruction at the canonical `address` under the status bits
/// `state`. Without them, an immediate whose width they decide is 8 bits
/// wide when `bytes` holds exactly two bytes (a saved instruction's own)
/// and 16 bits otherwise. `None` when bytes are missing.
pub(crate) fn decode(
    address: u64,
    bytes: &[u8],
    state: Option<u8>,
    mapping: Mapping,
) -> Option<Insn> {
    let address = u32::try_from(address).ok().filter(|a| *a < 1 << 24)?;
    let (mnemonic, mode) = OPCODES[usize::from(*bytes.first()?)];
    let immediate = |bit: u8| match state {
        Some(state) => 2 + u8::from(state & bit == 0),
        None => 2 + u8::from(bytes.len() != 2),
    };
    let len = match mode {
        Mode::Implied | Mode::Accumulator => 1,
        Mode::ImmA => immediate(M),
        Mode::ImmX => immediate(X),
        Mode::Imm8
        | Mode::Dp
        | Mode::DpX
        | Mode::DpY
        | Mode::DpInd
        | Mode::DpXInd
        | Mode::DpIndY
        | Mode::DpLong
        | Mode::DpLongY
        | Mode::Stack
        | Mode::StackIndY
        | Mode::Rel8 => 2,
        Mode::Abs
        | Mode::AbsX
        | Mode::AbsY
        | Mode::AbsInd
        | Mode::AbsXInd
        | Mode::AbsIndLong
        | Mode::Rel16
        | Mode::Move => 3,
        Mode::Long | Mode::LongX => 4,
    };
    let operand = bytes
        .get(1..usize::from(len))?
        .iter()
        .rev()
        .fold(0_u32, |value, byte| value << 8 | u32::from(*byte));
    let next = wrap(address, u32::from(len));
    let here = |offset: u32| address & 0xff_0000 | offset;
    let (flow, target) = match (mnemonic, mode) {
        ("bra", _) | ("brl", _) => (Flow::Branch, true),
        ("jmp", Mode::Abs) | ("jml", Mode::Long) => (Flow::Branch, true),
        ("jsr", Mode::Abs) | ("jsl", _) => (Flow::Call, true),
        ("jsr", _) => (Flow::IndirectCall, false),
        ("jmp" | "jml", _) => (Flow::IndirectBranch, false),
        ("rts" | "rtl" | "rti", _) => (Flow::Return, false),
        ("brk" | "cop" | "stp", _) => (Flow::Trap, false),
        (_, Mode::Rel8) => (Flow::Conditional, true),
        _ => (Flow::Next, false),
    };
    let target = target.then(|| match mode {
        Mode::Rel8 => wrap(next, operand as u8 as i8 as u32),
        Mode::Rel16 => wrap(next, operand),
        Mode::Long => mapping.canonical(operand).unwrap_or(operand),
        _ => here(operand),
    });
    Some(Insn {
        mnemonic,
        mode,
        address,
        len,
        operand,
        flow,
        target,
        state,
    })
}

impl Insn {
    pub(crate) fn next(&self) -> u32 {
        wrap(self.address, u32::from(self.len))
    }

    /// The status bits this instruction's effect depends on.
    pub(crate) fn relevant_state(&self) -> u8 {
        let widths = match width(self.mnemonic) {
            Width::None => 0,
            Width::A => M,
            Width::Index => X,
            Width::Both => STATE,
        };
        widths
            | if matches!(self.mnemonic, "adc" | "sbc") {
                DECIMAL
            } else {
                0
            }
    }
}

impl fmt::Display for Insn {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.mnemonic)?;
        let v = self.operand;
        match self.mode {
            Mode::Implied => {}
            Mode::Accumulator => f.write_str(" a")?,
            Mode::Imm8 => write!(f, " #${v:02x}")?,
            Mode::ImmA | Mode::ImmX if self.len == 2 => write!(f, " #${v:02x}")?,
            Mode::ImmA | Mode::ImmX => write!(f, " #${v:04x}")?,
            Mode::Dp => write!(f, " ${v:02x}")?,
            Mode::DpX => write!(f, " ${v:02x},x")?,
            Mode::DpY => write!(f, " ${v:02x},y")?,
            Mode::DpInd => write!(f, " (${v:02x})")?,
            Mode::DpXInd => write!(f, " (${v:02x},x)")?,
            Mode::DpIndY => write!(f, " (${v:02x}),y")?,
            Mode::DpLong => write!(f, " [${v:02x}]")?,
            Mode::DpLongY => write!(f, " [${v:02x}],y")?,
            Mode::Stack => write!(f, " ${v:02x},s")?,
            Mode::StackIndY => write!(f, " (${v:02x},s),y")?,
            Mode::Abs if self.mnemonic == "pea" => write!(f, " #${v:04x}")?,
            Mode::Abs => write!(f, " ${v:04x}")?,
            Mode::AbsX => write!(f, " ${v:04x},x")?,
            Mode::AbsY => write!(f, " ${v:04x},y")?,
            Mode::AbsInd => write!(f, " (${v:04x})")?,
            Mode::AbsXInd => write!(f, " (${v:04x},x)")?,
            Mode::AbsIndLong => write!(f, " [${v:04x}]")?,
            Mode::Long => write!(f, " ${v:06x}")?,
            Mode::LongX => write!(f, " ${v:06x},x")?,
            Mode::Rel8 => write!(f, " ${:06x}", self.target.unwrap_or_default())?,
            Mode::Rel16 => {
                let target = wrap(self.next(), v);
                write!(f, " ${target:06x}")?;
            }
            // Encoded destination first, written source first.
            Mode::Move => write!(f, " ${:02x},${:02x}", v >> 8, v & 0xff)?,
        }
        let Some(state) = self.state else {
            return Ok(());
        };
        let relevant = self.relevant_state();
        if relevant == 0 {
            return Ok(());
        }
        f.write_str(" ;")?;
        if relevant & M != 0 {
            f.write_str(if state & M != 0 { " a8" } else { " a16" })?;
        }
        if relevant & X != 0 {
            f.write_str(if state & X != 0 { " x8" } else { " x16" })?;
        }
        if relevant & state & DECIMAL != 0 {
            f.write_str(" decimal")?;
        }
        Ok(())
    }
}

/// The status bits an instruction's text says it was decoded under.
fn text_state(text: &str) -> Option<u8> {
    let (_, note) = text.split_once(" ; ")?;
    let mut state = 0;
    for word in note.split(' ') {
        state |= match word {
            "a8" => M,
            "x8" => X,
            "decimal" => DECIMAL,
            "a16" | "x16" => 0,
            _ => return None,
        };
    }
    Some(state)
}

/// The instruction of a saved record: its hex bytes and its text.
pub(crate) fn record_instruction(
    address: u64,
    hex: &str,
    text: &str,
    mapping: Mapping,
) -> Option<Insn> {
    let mut raw = [0_u8; MAX_INSTRUCTION_BYTES];
    let len = crate::ir::decode_hex_into(hex, &mut raw)?;
    let instruction = decode(address, &raw[..len], text_state(text), mapping)?;
    (usize::from(instruction.len) == len).then_some(instruction)
}

/// The instruction of lifted IR: its hex bytes, without the status bits.
pub(crate) fn hex_instruction(address: u64, hex: &str, mapping: Mapping) -> Option<Insn> {
    let mut raw = [0_u8; MAX_INSTRUCTION_BYTES];
    let len = crate::ir::decode_hex_into(hex, &mut raw)?;
    decode(address, &raw[..len], None, mapping)
}

pub(crate) fn flow_control(flow: Flow) -> FlowControl {
    match flow {
        Flow::Next => FlowControl::Next,
        Flow::Branch => FlowControl::UnconditionalBranch,
        Flow::Conditional => FlowControl::ConditionalBranch,
        Flow::Call => FlowControl::Call,
        Flow::IndirectBranch => FlowControl::IndirectBranch,
        Flow::IndirectCall => FlowControl::IndirectCall,
        Flow::Return => FlowControl::Return,
        Flow::Trap => FlowControl::Exception,
    }
}

/// One decode for the analysis' instruction stream.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Compact {
    instruction: Option<Insn>,
    /// The instruction's length, or the bytes left when some are missing.
    pub len: u8,
}

impl Compact {
    pub(crate) fn decode(address: u64, bytes: &[u8], state: Option<u8>, mapping: Mapping) -> Self {
        let instruction = decode(address, bytes, state, mapping);
        Self {
            instruction,
            len: instruction.map_or(bytes.len().min(MAX_INSTRUCTION_BYTES) as u8, |i| i.len),
        }
    }

    pub(crate) fn flow(&self) -> Option<FlowControl> {
        self.instruction.map(|i| flow_control(i.flow))
    }

    pub(crate) fn target(&self) -> Option<u64> {
        self.instruction?.target.map(u64::from)
    }

    pub(crate) fn next_ip(&self, address: u64) -> u64 {
        u64::from(wrap(address as u32, u32::from(self.len)))
    }

    pub(crate) fn text(&self) -> String {
        self.instruction.map_or_else(
            || "truncated 65816 instruction".to_owned(),
            |i| i.to_string(),
        )
    }
}

#[cfg(test)]
#[path = "w65816_tests.rs"]
mod tests;
