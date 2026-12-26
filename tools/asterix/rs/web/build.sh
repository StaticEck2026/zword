#!/bin/sh
# makes asterix.html (needs: rustup target add wasm32-unknown-unknown, and wasm-opt from binaryen)
set -e
cd "$(dirname "$0")/.."
CARGO_PROFILE_RELEASE_OPT_LEVEL=s cargo build --release -p asterix_web --target wasm32-unknown-unknown --target-dir target/web
wasm-opt --strip-debug --asyncify --pass-arg=asyncify-imports@page.next target/web/wasm32-unknown-unknown/release/asterix_web.wasm -o target/asterix.wasm
python3 -c "
import base64
p=open('web/page.html').read().replace('@@WASM@@',base64.b64encode(open('target/asterix.wasm','rb').read()).decode())
open('target/asterix.html','w').write(p);print(len(p))"
