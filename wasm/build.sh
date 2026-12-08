#!/bin/sh
# the numeric cores built for the game: wasm/ -> mvcore.wasm (the wasm32 target: dnf install rust-std-static-wasm32-unknown-unknown lld)
set -e
cd "$(dirname "$0")"
cargo build --release --target wasm32-unknown-unknown
cp target/wasm32-unknown-unknown/release/mvcore.wasm ../mvcore.wasm
command -v wasm-opt >/dev/null && wasm-opt -O3 ../mvcore.wasm -o ../mvcore.wasm || true
ls -l ../mvcore.wasm
