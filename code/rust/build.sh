#!/bin/sh
# the numeric cores built for the game: code/rust -> code/js/engine/mvcore.wasm (the wasm32 target: dnf install rust-std-static-wasm32-unknown-unknown lld)
set -e
cd "$(dirname "$0")"
cargo build --release --target wasm32-unknown-unknown
cp target/wasm32-unknown-unknown/release/mvcore.wasm ../js/engine/mvcore.wasm
command -v wasm-opt >/dev/null && wasm-opt -O3 ../js/engine/mvcore.wasm -o ../js/engine/mvcore.wasm || true
ls -l ../js/engine/mvcore.wasm
