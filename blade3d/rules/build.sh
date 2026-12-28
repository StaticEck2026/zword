#!/bin/sh
# the rules for this computer and for 64-bit tablets; NDK: the folder of Google's Android NDK
cd "$(dirname "$0")"; B=$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=$B/aarch64-linux-android24-clang
for t in ${TARGETS:-x86_64-unknown-linux-gnu aarch64-linux-android}; do
  case $t in aarch64*) export RUSTFLAGS="-C link-arg=-Wl,-z,max-page-size=16384";; *) unset RUSTFLAGS;; esac
  cargo build --release --target $t || exit 1
done
