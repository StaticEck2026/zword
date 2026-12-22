//! End-to-end checks of Super Nintendo ROMs through the CLI.
//!
//! The fixture is `tests/fixtures/w65816/rom.bin`, assembled from `rom.s`.
//! Expected addresses come from the linker's symbol table (see the fixture
//! README), never from zword's output.

use std::{fs, path::PathBuf, process::Command};

use serde_json::Value;

const RESET: u64 = 0x80_8000;
const CLEAR: u64 = 0x80_802b;
const HANDLERS: [u64; 3] = [0x80_8039, 0x80_8040, 0x80_804a];
const TABLE: u64 = 0x80_8050;
const BELOW: u64 = 0x80_8060;
const NARROW: u64 = 0x80_8069;
const VBLANK: u64 = 0x80_807c;
const UNUSED: u64 = 0x80_8084;
const SCALE: u64 = 0x81_8000;

struct Store(PathBuf);

impl Store {
    fn new(name: &str) -> Self {
        let path = std::env::temp_dir().join(format!("zword-snes-{name}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&path);
        fs::create_dir_all(&path).unwrap();
        Self(path)
    }

    fn run(&self, args: &[&str]) -> (bool, String) {
        let output = Command::new(env!("CARGO_BIN_EXE_zword"))
            .args(args)
            .arg("--store")
            .arg(self.0.join("store"))
            .output()
            .expect("running zword");
        let text = |bytes: &[u8]| String::from_utf8_lossy(bytes).into_owned();
        if output.status.success() {
            (true, text(&output.stdout))
        } else {
            (false, text(&output.stdout) + &text(&output.stderr))
        }
    }

    fn zword(&self, args: &[&str]) -> Value {
        let (ok, text) = self.run(args);
        assert!(ok, "zword {args:?} failed: {text}");
        serde_json::from_str(text.trim()).unwrap_or_else(|error| panic!("{error}: {text}"))
    }

    /// Write `bytes` to a file of its own.
    fn file(&self, name: &str, bytes: &[u8]) -> String {
        let path = self.0.join(name);
        fs::write(&path, bytes).unwrap();
        path.to_str().unwrap().to_owned()
    }

    fn select(&self, path: &str) -> String {
        self.zword(&["firmware", "select", path])["binary_id"]
            .as_str()
            .unwrap()
            .to_owned()
    }

    fn pseudocode(&self, id: &str, address: u64) -> (String, String) {
        let answer = self.zword(&["decompile", id, &format!("{address:#x}"), "--assume-entry"]);
        (
            answer["decompilation"]["status"]
                .as_str()
                .unwrap()
                .to_owned(),
            answer["pseudocode"].as_str().unwrap().to_owned(),
        )
    }

    /// The instructions of the function at `address`, as text.
    fn texts(&self, id: &str, address: u64) -> Vec<String> {
        let address = format!("{address:#x}");
        self.zword(&["analyze-id", id, "--address", &address]);
        self.zword(&["read", id, &address])["blocks"]
            .as_array()
            .unwrap()
            .iter()
            .flat_map(|block| block["instructions"].as_array().unwrap())
            .map(|instruction| instruction["text"].as_str().unwrap().to_owned())
            .collect()
    }
}

impl Drop for Store {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn rom_bytes() -> Vec<u8> {
    fs::read(PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/w65816/rom.bin"))
        .unwrap()
}

#[test]
fn a_rom_is_recognized_by_its_header() {
    let store = Store::new("header");
    let rom = store.file("rom.sfc", &rom_bytes());
    let report = store.zword(&["firmware", "inspect", &rom]);
    assert_eq!(report["payload_kind"], "super_nintendo");
    let details = &report["super_nintendo"];
    assert_eq!(details["architecture"], "w65816_lorom");
    assert_eq!(details["mapping_state"], "header");
    assert_eq!(details["header"]["title"], "ZWORD TEST ROM");
    assert_eq!(details["header"]["file_offset"], 0x7fc0);
    assert_eq!(details["header"]["checksum_valid"], true);
    assert_eq!(details["entry"], RESET);
    let vectors: Vec<_> = details["vectors"]
        .as_array()
        .unwrap()
        .iter()
        .map(|vector| (vector["name"].as_str().unwrap(), vector["address"].as_u64()))
        .collect();
    for vector in [
        ("reset", Some(RESET)),
        ("nmi", Some(VBLANK)),
        ("irq", Some(UNUSED)),
    ] {
        assert!(vectors.contains(&vector), "{vectors:x?}");
    }
    // reset, vblank, unused, clear, scale, below, narrow and the handlers.
    let code = &details["code"];
    assert_eq!(code["functions"], 10, "{code}");
    assert_eq!(code["pointer_tables"], 1);
    assert_eq!(code["pointer_table_entries"], 4);
    assert_eq!(code["width_conflicts"], 0);
    assert_eq!(code["paths_into_data"], 0);
}

#[test]
fn a_copier_header_moves_the_file_offsets_only() {
    let store = Store::new("copier");
    let mut bytes = vec![0; 512];
    bytes.extend(rom_bytes());
    let rom = store.file("rom.smc", &bytes);
    let selected = store.zword(&["firmware", "select", &rom]);
    let details = &selected["super_nintendo"];
    assert_eq!(details["copier_header_bytes"], 512);
    assert_eq!(details["header"]["file_offset"], 512 + 0x7fc0);
    let segments = selected["view"]["segments"].as_array().unwrap();
    assert_eq!(segments.len(), 2);
    assert_eq!(segments[0]["address"], 0x80_8000);
    assert_eq!(segments[0]["file_offset"], 512);
    assert_eq!(segments[1]["address"], 0x81_8000);
    let id = selected["binary_id"].as_str().unwrap();
    assert_eq!(store.texts(id, RESET)[0], "sei");
}

#[test]
fn a_mapping_can_be_named_when_no_header_says_it() {
    let store = Store::new("named");
    let mut bytes = rom_bytes();
    bytes[0x7fc0..0x7fe0].fill(0);
    let rom = store.file("rom.bin", &bytes);
    assert_eq!(
        store.zword(&["firmware", "inspect", &rom])["status"],
        "unsupported"
    );
    let report = store.zword(&["firmware", "inspect", &rom, "--arch", "snes-lorom"]);
    assert_eq!(report["super_nintendo"]["mapping_state"], "user_supplied");
    assert_eq!(report["super_nintendo"]["entry"], RESET);
    // An address in a mirror is the same entry.
    let report = store.zword(&[
        "firmware",
        "inspect",
        &rom,
        "--arch",
        "snes-lorom",
        "--entry",
        "0x8060",
    ]);
    assert_eq!(report["super_nintendo"]["entry_points"], 4);
    for bad in [
        &["--arch", "snes-lorom", "--base", "0x8000"][..],
        &["--arch", "snes-lorom", "--entry", "0x7e0000"],
        &["--arch", "snes-hirom"],
    ] {
        let mut args = vec!["firmware", "inspect", &rom];
        args.extend(bad);
        let (ok, text) = store.run(&args);
        assert!(!ok, "{bad:?}: {text}");
    }
}

#[test]
fn instructions_are_read_under_the_widths_they_run_with() {
    let store = Store::new("widths");
    let id = store.select(&store.file("rom.sfc", &rom_bytes()));
    assert_eq!(
        store.texts(&id, HANDLERS[1]),
        [
            "sep #$20",
            "lda #$12 ; a8",
            "sta $0202 ; a8",
            "rep #$20",
            "rts"
        ]
    );
    let narrow = store.texts(&id, NARROW);
    assert!(narrow.contains(&"ldy #$07 ; x8".to_owned()), "{narrow:?}");
    let reset = store.texts(&id, RESET);
    for text in [
        "ldx #$1fff ; x16",
        "lda #$0000 ; a16",
        // Operands as encoded; graph targets are canonical.
        "jsr $802b",
        "jsl $018000",
        "jsr ($8050,x)",
        "bcs $808016",
    ] {
        assert!(reset.contains(&text.to_owned()), "{text} in {reset:?}");
    }
}

#[test]
fn a_sweep_finds_every_routine_and_callers_name_the_table() {
    let store = Store::new("sweep");
    let id = store.select(&store.file("rom.sfc", &rom_bytes()));
    let prepared = store.zword(&["sweep-prepare", &id]);
    let sweep = prepared["sweep_id"].as_str().unwrap();
    let finished = store.zword(&["sweep-run", &id, sweep, "--all"]);
    assert_eq!(finished["stop_reason"], "finished", "{finished}");
    let page = store.zword(&["sweep-page", &id, sweep]);
    let mut found: Vec<u64> = page["entries"]
        .as_array()
        .unwrap()
        .iter()
        .map(|entry| entry["candidate"]["address"].as_u64().unwrap())
        .collect();
    found.sort_unstable();
    assert_eq!(
        found,
        [
            RESET,
            CLEAR,
            HANDLERS[0],
            HANDLERS[1],
            HANDLERS[2],
            BELOW,
            NARROW,
            VBLANK,
            UNUSED,
            SCALE
        ]
    );
    for target in [CLEAR, HANDLERS[1], SCALE] {
        let callers = store
            .zword(&["callers", &id, &format!("{target:#x}")])
            .to_string();
        assert!(callers.contains("808000"), "{target:#x}: {callers}");
    }
}

#[test]
fn pseudocode_shows_results_outside_the_accumulator() {
    let store = Store::new("pseudocode");
    let id = store.select(&store.file("rom.sfc", &rom_bytes()));

    let (status, text) = store.pseudocode(&id, HANDLERS[0]);
    assert_eq!(status, "complete", "{text}");
    assert!(
        text.contains("*(uint16_t*)(w65_db + 0x200) = 0x1234;"),
        "{text}"
    );

    let (status, text) = store.pseudocode(&id, BELOW);
    assert_eq!(status, "partial", "{text}");
    assert!(
        text.contains("if (w65_a < 0xa) return; /* c = 1:"),
        "{text}"
    );
    assert!(text.contains("return; /* c = 0:"), "{text}");

    let (_, text) = store.pseudocode(&id, RESET);
    assert!(text.contains("__result_w65_c()"), "{text}");
    assert!(text.contains("sub_818000("), "{text}");

    // `phb` ... `plb`: the data bank comes back, so only Y is named.
    let (_, text) = store.pseudocode(&id, SCALE);
    assert!(text.contains("__load24(w65_d + 0x10)"), "{text}");
    assert!(text.contains("/* y = 4:"), "{text}");
    assert_eq!(text.matches("left for the caller").count(), 1, "{text}");

    // The table's length is an inference, and the graph says so.
    let graph = store.zword(&["read", &id, &format!("{RESET:#x}")]);
    let warnings = graph["warnings"].to_string();
    assert!(
        warnings.contains(&format!("4-entry table at {TABLE:#x} (length inferred)")),
        "{warnings}"
    );
}
