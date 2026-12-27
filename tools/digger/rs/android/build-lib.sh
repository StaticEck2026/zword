# the library for each kind of Android processor; needs only Rust (rustup target add ...)
cd "$(dirname "$0")/.."
# KINDS=... for others, such as x86_64-linux-android:x86_64 i686-linux-android:x86
for t in ${KINDS:-aarch64-linux-android:arm64-v8a armv7-linux-androideabi:armeabi-v7a}; do
  T=${t%%:*}; L=$(echo "CARGO_TARGET_${T}_LINKER" | tr a-z- A-Z_)
  env "$L=rust-lld" CARGO_PROFILE_RELEASE_PANIC=abort RUSTFLAGS="-C linker-flavor=ld.lld -C default-linker-libraries=no -C relocation-model=pic -C strip=debuginfo -C link-arg=-z -C link-arg=defs -C link-arg=-z -C link-arg=max-page-size=16384 -C link-arg=-soname=libdigger.so" \
    cargo build --release -p digger_android --target $T --target-dir target/android 2>&1 | grep -E "^error|warning: unused|Finished|undefined" -A6
  mkdir -p target/apk/lib/${t##*:}; cp target/android/$T/release/libdigger_android.so target/apk/lib/${t##*:}/libdigger.so
done
