# libpunisher.so for 64 bit Android tablets; needs only Rust (rustup target add aarch64-linux-android), no NDK.
# First pass: link and see what is missing; second: against stand-ins that say which system library has it.
cd "$(dirname "$0")/.."; T=aarch64-linux-android; O=${CARGO_TARGET_DIR:-target}/android; S=$O/stubs; mkdir -p $S; PY=${PYTHON:-python3}
build() { env CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=rust-lld RUSTFLAGS="-C linker-flavor=ld.lld -C default-linker-libraries=no -C relocation-model=pic -C strip=${STRIP:-debuginfo} -L native=$S -C link-arg=-z -C link-arg=max-page-size=16384 -C link-arg=-soname=libpunisher.so -C link-arg=--no-as-needed" \
  cargo build --release -p punisher_android --target $T --target-dir $O 2>&1 | grep -E "^error|Finished|undefined|unable" -A8 | cut -c1-400 | head -40; }
[ -f $S/libc.so ] || { : > $S/none; $PY android/stub.py $S/none $S; }
$PY - "$S" <<'P'
# an archive with nothing in it where the ready-made library asks for the unwinder; lib.rs has what is needed of it
import sys; open(sys.argv[1]+'/libunwind.a','wb').write(b'!<arch>\n')
P
build
$PY android/names.py $O/$T/release/libpunisher_android.so undefined > $S/names || exit 1
$PY android/stub.py $S/names $S; touch android/src/lib.rs; build
if grep -q _Unwind $S/names; then echo UNWINDER MISSING; exit 1; fi; mkdir -p $O/apk/lib/arm64-v8a; cp $O/$T/release/libpunisher_android.so $O/apk/lib/arm64-v8a/libpunisher.so; $PY android/names.py $O/apk/lib/arm64-v8a/libpunisher.so needs; ls -l $O/apk/lib/arm64-v8a
