//! The register widths each instruction of a 65816 ROM runs with, found by
//! following its code from the entry points.
//!
//! Each function is followed once for every state (widths and decimal mode)
//! it is called in. A call continues in the state the callee returns in;
//! `php` ... `plp` restores what it saved. Function pointer tables read by
//! `jmp (table,x)` and `jsr (table,x)` are followed too.
//!
//! What rests on an inference:
//!
//! - **Table lengths.** Nothing bounds the index register. A table is read
//!   up to the first of its own targets that lies after it (code cannot
//!   start inside the table), to a zero entry, to an entry that does not
//!   point into ROM or points at `brk`, `cop`, `wdm` or `stp`, to code
//!   already followed, or to 256 entries.
//! - **Callees with more than one exit state**, and callees that never
//!   return, are taken to return in the state they were called in.
//! - **A `plp` without its `php`** in the function keeps the state.
//!
//! An instruction reached in two states that matter to it is recorded with
//! the first and marked ([`Site::conflict`]).

use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};

use super::{DECIMAL, Flow, Insn, M, Mapping, Mode, RESET_STATE, STATE, X, decode};

const MAX_TABLE_ENTRIES: u32 = 256;
/// Instructions followed, counted once per function and state.
const MAX_STEPS: usize = 8_000_000;
const MAX_SAVED_STATES: usize = 16;

/// ROM bytes by canonical address.
pub(crate) struct Rom {
    pub mapping: Mapping,
    /// Address and bytes of each mapped part, in address order.
    parts: Vec<(u32, Vec<u8>)>,
}

impl Rom {
    pub(crate) fn new(mapping: Mapping, mut parts: Vec<(u32, Vec<u8>)>) -> Self {
        parts.sort_by_key(|part| part.0);
        Self { mapping, parts }
    }

    fn bytes(&self, address: u32) -> &[u8] {
        let index = self.parts.partition_point(|part| part.0 <= address);
        index
            .checked_sub(1)
            .and_then(|index| {
                let (start, bytes) = &self.parts[index];
                bytes.get((address - start) as usize..)
            })
            .unwrap_or_default()
    }

    /// The instruction at `address`, not running past its bank.
    fn decode(&self, address: u32, state: u8) -> Option<Insn> {
        let left = 0x1_0000 - (address & 0xffff) as usize;
        let bytes = self.bytes(address);
        decode(
            u64::from(address),
            &bytes[..bytes.len().min(left).min(4)],
            Some(state),
            self.mapping,
        )
    }

    fn word(&self, address: u32) -> Option<u16> {
        match self.bytes(address) {
            [low, high, ..] if address & 0xffff != 0xffff => {
                Some(u16::from_le_bytes([*low, *high]))
            }
            _ => None,
        }
    }
}

/// One followed instruction.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Site {
    pub state: u8,
    pub len: u8,
    /// Also reached in another state that changes what it does.
    pub conflict: bool,
}

/// A table of code pointers read by an indirect jump or call.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Table {
    pub address: u32,
    pub targets: Vec<u32>,
}

impl Table {
    /// What a graph says about the transfer at `address` through this
    /// table: its handlers are functions of their own.
    pub(crate) fn warning(&self, transfer: &str, address: u64) -> String {
        const MAX_LISTED: usize = 16;
        let mut handlers: Vec<String> = Vec::new();
        for target in &self.targets {
            let target = format!("0x{target:x}");
            if !handlers.contains(&target) {
                handlers.push(target);
            }
        }
        let more = handlers.len().saturating_sub(MAX_LISTED);
        handlers.truncate(MAX_LISTED);
        let more = if more == 0 {
            String::new()
        } else {
            format!(" and {more} more")
        };
        format!(
            "{transfer} at 0x{address:x} goes to a handler of the {}-entry table at 0x{:x} (length \
             inferred): {}{more}",
            self.targets.len(),
            self.address,
            handlers.join(", ")
        )
    }
}

/// Why a function start is one.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub(crate) enum Origin {
    Entry,
    /// Called by the instruction at this address.
    Called(u32),
    /// Named by the table entry at this address.
    Table(u32),
    /// Jumped to by the instruction at this address, and before every other
    /// start in its bank: no other function's extent holds it.
    Jumped(u32),
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Start {
    pub origin: Origin,
    /// The state it is first entered in.
    pub state: u8,
    /// The state was chosen here, not observed at a caller.
    pub assumed: bool,
}

#[derive(Default)]
pub(crate) struct Trace {
    sites: BTreeMap<u32, Site>,
    pub starts: BTreeMap<u32, Start>,
    /// By the address of the indirect jump or call.
    pub tables: BTreeMap<u32, Table>,
    /// Where a path ran into bytes that are not code of the ROM.
    pub invalid: BTreeSet<u32>,
    /// The step limit stopped the trace.
    pub truncated: bool,
}

struct Path {
    address: u32,
    state: u8,
    saved: Vec<u8>,
    /// The first byte of the instruction before, for `clc`/`sec`, `xce`.
    previous: &'static str,
}

struct Frame {
    function: u32,
    state: u8,
    paths: Vec<Path>,
    seen: HashSet<(u32, u8)>,
    exits: BTreeSet<u8>,
}

/// The state and followed bytes while a trace runs.
struct Tracer<'a> {
    rom: &'a Rom,
    trace: Trace,
    /// Bytes of followed instructions.
    code: HashSet<u32>,
    /// The exit state of a function by its entry state.
    exits: HashMap<(u32, u8), u8>,
    steps: usize,
    /// The addresses direct jumps reach, and the first jump to each.
    jumps: BTreeMap<u32, u32>,
}

impl Trace {
    /// Follow the ROM from `entries` in order.
    pub(crate) fn of(rom: &Rom, entries: &[u32]) -> Self {
        let mut tracer = Tracer {
            rom,
            trace: Self::default(),
            code: HashSet::new(),
            exits: HashMap::new(),
            steps: 0,
            jumps: BTreeMap::new(),
        };
        for (index, &entry) in entries.iter().enumerate() {
            let traced = tracer.trace.sites.get(&entry).map(|site| site.state);
            let (state, assumed) = match traced {
                Some(state) => (state, false),
                None if index == 0 => (RESET_STATE, false),
                None => tracer.guess(entry),
            };
            tracer.run(entry, state);
            let start = tracer.trace.starts.entry(entry).or_insert(Start {
                origin: Origin::Entry,
                state,
                assumed,
            });
            start.origin = Origin::Entry;
        }
        tracer.first_in_bank();
        tracer.trace
    }

    /// The same trace continued from an address it did not reach.
    pub(crate) fn from_address(rom: &Rom, entry: u32) -> Self {
        let mut tracer = Tracer {
            rom,
            trace: Self::default(),
            code: HashSet::new(),
            exits: HashMap::new(),
            steps: 0,
            jumps: BTreeMap::new(),
        };
        let (state, assumed) = tracer.guess(entry);
        tracer.run(entry, state);
        tracer.trace.starts.insert(
            entry,
            Start {
                origin: Origin::Entry,
                state,
                assumed,
            },
        );
        tracer.trace
    }

    pub(crate) fn site(&self, address: u64) -> Option<Site> {
        self.sites.get(&u32::try_from(address).ok()?).copied()
    }

    pub(crate) fn state(&self, address: u64) -> Option<u8> {
        self.site(address).map(|site| site.state)
    }

    /// The table the indirect jump or call at `address` reads.
    pub(crate) fn table(&self, address: u64) -> Option<&Table> {
        self.tables.get(&u32::try_from(address).ok()?)
    }

    pub(crate) fn instructions(&self) -> usize {
        self.sites.len()
    }

    pub(crate) fn code_bytes(&self) -> usize {
        self.sites.values().map(|site| usize::from(site.len)).sum()
    }

    pub(crate) fn conflicts(&self) -> usize {
        self.sites.values().filter(|site| site.conflict).count()
    }
}

impl Tracer<'_> {
    /// The state to enter an address nothing followed so far calls: the one
    /// whose first instructions run into the fewest bytes that are not
    /// code. The flag says whether the choice changes any of them.
    fn guess(&self, entry: u32) -> (u8, bool) {
        let mut best = (usize::MAX, RESET_STATE);
        let mut readings = Vec::new();
        for state in [M | X, M, 0, X] {
            let (bad, reading) = self.peek(entry, state);
            if bad < best.0 {
                best = (bad, state);
            }
            readings.push(reading);
        }
        let matters = readings.windows(2).any(|pair| pair[0] != pair[1]);
        (best.1, matters)
    }

    /// The first instructions from `entry`, not entering calls: how many
    /// paths leave the code, and each instruction with the state bits it
    /// depends on.
    fn peek(&self, entry: u32, state: u8) -> (usize, BTreeMap<u32, u8>) {
        const MAX_PEEKED: usize = 200;
        let mut bad = 0;
        let mut reading = BTreeMap::new();
        let mut work = vec![(entry, state)];
        while let Some((mut address, mut state)) = work.pop() {
            while reading.len() < MAX_PEEKED && !reading.contains_key(&address) {
                let instruction = self.rom.decode(address, state);
                let Some(i) = instruction.filter(|i| !is_not_code(i.mnemonic)) else {
                    bad += 1;
                    break;
                };
                reading.insert(address, state & i.relevant_state());
                state = after(&i, state);
                match i.flow {
                    Flow::Conditional => work.extend(i.target.map(|target| (target, state))),
                    Flow::Branch => {
                        let Some(target) = i.target else { break };
                        address = target;
                        continue;
                    }
                    Flow::Next | Flow::Call | Flow::IndirectCall => {}
                    _ => break,
                }
                address = i.next();
            }
        }
        (bad, reading)
    }

    /// Start a function at the first address a jump reaches in a bank when
    /// it lies before every start there. A function's extent runs from its
    /// start to the next, so that code would belong to none.
    fn first_in_bank(&mut self) {
        let mut bank = None;
        for (target, source) in std::mem::take(&mut self.jumps) {
            if bank.replace(target >> 16) == Some(target >> 16) {
                continue;
            }
            let before = target & 0xff_0000..=target;
            if self.trace.starts.range(before).next().is_none()
                && let Some(site) = self.trace.sites.get(&target)
            {
                self.start(target, Origin::Jumped(source), site.state);
            }
        }
    }

    fn start(&mut self, address: u32, origin: Origin, state: u8) {
        self.trace.starts.entry(address).or_insert(Start {
            origin,
            state,
            assumed: false,
        });
    }

    fn frame(&mut self, function: u32, state: u8) -> Frame {
        // Until its paths are done, a recursive call sees the function
        // return in the state it was entered in.
        self.exits.insert((function, state), state);
        Frame {
            function,
            state,
            paths: vec![Path {
                address: function,
                state,
                saved: Vec::new(),
                previous: "",
            }],
            seen: HashSet::new(),
            exits: BTreeSet::new(),
        }
    }

    fn run(&mut self, function: u32, state: u8) {
        if self.exits.contains_key(&(function, state)) {
            return;
        }
        let mut frames = vec![self.frame(function, state)];
        while let Some(mut frame) = frames.pop() {
            let Some(path) = frame.paths.pop() else {
                let mut exits = frame.exits.iter();
                if let (Some(&exit), None) = (exits.next(), exits.next()) {
                    self.exits.insert((frame.function, frame.state), exit);
                }
                continue;
            };
            let callee = self.follow(&mut frame, path);
            frames.push(frame);
            if let Some((function, state)) = callee {
                let callee = self.frame(function, state);
                frames.push(callee);
            }
        }
    }

    /// Follow one path to its end. A call to a function whose exit state is
    /// not known yet puts the path back at the call and names the callee.
    fn follow(&mut self, frame: &mut Frame, mut path: Path) -> Option<(u32, u8)> {
        loop {
            if frame.seen.contains(&(path.address, path.state)) {
                return None;
            }
            self.steps += 1;
            if self.steps > MAX_STEPS {
                self.trace.truncated = true;
                return None;
            }
            let instruction = self.rom.decode(path.address, path.state);
            let Some(i) = instruction.filter(|i| !is_not_code(i.mnemonic)) else {
                self.trace.invalid.insert(path.address);
                return None;
            };
            self.record(&i, path.state);
            // The functions this instruction enters.
            let table = (i.mode == Mode::AbsXInd && i.flow != Flow::Next).then(|| self.table(&i));
            let callees: Vec<u32> = match (&table, i.flow, i.target) {
                (Some(targets), _, _) => targets.clone(),
                (None, Flow::Call, Some(target)) if !self.rom.bytes(target).is_empty() => {
                    self.start(target, Origin::Called(i.address), path.state);
                    vec![target]
                }
                _ => Vec::new(),
            };
            let mut returned = BTreeSet::new();
            for callee in callees {
                match self.exits.get(&(callee, path.state)) {
                    Some(&exit) => {
                        returned.insert(exit);
                    }
                    None => {
                        let state = path.state;
                        frame.paths.push(path);
                        return Some((callee, state));
                    }
                }
            }
            frame.seen.insert((path.address, path.state));
            match i.mnemonic {
                "php" if path.saved.len() < MAX_SAVED_STATES => path.saved.push(path.state),
                "plp" => path.state = path.saved.pop().unwrap_or(path.state),
                "xce" if path.previous == "sec" => path.state |= M | X,
                _ => path.state = after(&i, path.state),
            }
            path.previous = i.mnemonic;
            match i.flow {
                Flow::Next => path.address = i.next(),
                Flow::Call | Flow::IndirectCall => {
                    if returned.len() == 1 {
                        path.state = returned.pop_first().unwrap_or(path.state);
                    }
                    path.address = i.next();
                }
                Flow::Branch => match i.target.filter(|t| !self.rom.bytes(*t).is_empty()) {
                    Some(target) => {
                        self.jumps.entry(target).or_insert(i.address);
                        path.address = target;
                    }
                    None => return None,
                },
                Flow::Conditional => {
                    if let Some(target) = i.target {
                        frame.paths.push(Path {
                            address: target,
                            state: path.state,
                            saved: path.saved.clone(),
                            previous: "",
                        });
                    }
                    path.address = i.next();
                }
                Flow::IndirectBranch => {
                    frame.exits.extend(returned);
                    return None;
                }
                Flow::Return => {
                    frame.exits.insert(path.state);
                    return None;
                }
                Flow::Trap => return None,
            }
        }
    }

    fn record(&mut self, i: &Insn, state: u8) {
        let relevant = i.relevant_state();
        let mut new = false;
        let site = self.trace.sites.entry(i.address).or_insert_with(|| {
            new = true;
            Site {
                state,
                len: i.len,
                conflict: false,
            }
        });
        site.conflict |= (site.state ^ state) & relevant != 0;
        if new {
            self.code
                .extend((0..u32::from(i.len)).map(|offset| i.address + offset));
        }
    }

    /// The targets of the table an indexed indirect transfer reads, read
    /// the first time it is reached.
    fn table(&mut self, i: &Insn) -> Vec<u32> {
        if let Some(table) = self.trace.tables.get(&i.address) {
            return table.targets.clone();
        }
        let bank = i.address & 0xff_0000;
        let base = bank | i.operand;
        let mut end = bank + 0x1_0000;
        let mut targets = Vec::new();
        for index in 0..MAX_TABLE_ENTRIES {
            let slot = base + index * 2;
            if slot + 1 >= end || self.code.contains(&slot) {
                break;
            }
            let Some(entry) = self.rom.word(slot).filter(|entry| *entry != 0) else {
                break;
            };
            let target = bank | u32::from(entry);
            let first = self.rom.decode(target, RESET_STATE);
            if first.is_none_or(|i| is_not_code(i.mnemonic)) {
                break;
            }
            if target > base {
                end = end.min(target);
            }
            targets.push(target);
        }
        // The last entries may lie past a target found after them.
        targets.truncate(((end - base) / 2) as usize);
        for (index, &target) in targets.iter().enumerate() {
            self.start(
                target,
                Origin::Table(base + index as u32 * 2),
                i.state.unwrap_or(0),
            );
        }
        self.trace.tables.insert(
            i.address,
            Table {
                address: base,
                targets: targets.clone(),
            },
        );
        targets
    }
}

/// Instructions a game's code does not run: a path that reaches one has run
/// into data.
fn is_not_code(mnemonic: &str) -> bool {
    matches!(mnemonic, "brk" | "cop" | "wdm" | "stp")
}

/// The state after an instruction that sets it from its own bytes.
fn after(i: &Insn, state: u8) -> u8 {
    match i.mnemonic {
        "rep" => state & !(i.operand as u8 & STATE),
        "sep" => state | i.operand as u8 & STATE,
        "cld" => state & !DECIMAL,
        "sed" => state | DECIMAL,
        _ => state,
    }
}
