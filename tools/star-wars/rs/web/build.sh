#!/bin/sh
# makes star-wars-hd.html (needs: rustup target add wasm32-unknown-unknown, and wasm-opt from binaryen)
set -e
cd "$(dirname "$0")/.."
CARGO_PROFILE_RELEASE_OPT_LEVEL=3 cargo build --release -p sw_web --target wasm32-unknown-unknown --target-dir target/web
wasm-opt --strip-debug --asyncify --pass-arg=asyncify-imports@page.next target/web/wasm32-unknown-unknown/release/sw_web.wasm -o target/sw.wasm
python3 -c "
import base64
p=open('web/page.html').read().replace('@@WASM@@',base64.b64encode(open('target/sw.wasm','rb').read()).decode())
open('target/star-wars-hd.html','w').write(p);print(len(p))"
