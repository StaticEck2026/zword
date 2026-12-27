#!/bin/sh
# makes castle-of-illusion.html (needs: rustup target add wasm32-unknown-unknown, and wasm-opt from binaryen)
set -e
cd "$(dirname "$0")/.."
CARGO_PROFILE_RELEASE_OPT_LEVEL=s cargo build --release -p castle_web --target wasm32-unknown-unknown --target-dir target/web
wasm-opt --strip-debug --asyncify --pass-arg=asyncify-imports@page.next target/web/wasm32-unknown-unknown/release/castle_web.wasm -o target/castle.wasm
python3 -c "
import base64
p=open('web/page.html').read().replace('@@WASM@@',base64.b64encode(open('target/castle.wasm','rb').read()).decode())
open('target/castle-of-illusion.html','w').write(p);print(len(p))"
