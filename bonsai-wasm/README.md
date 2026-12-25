# Experimental Bonsai browser adapter

This adapter wraps the upstream `zpq-blake2-160 = 0.5.0-alpha.1` reference
implementation. It only derives a Bonsai public key and checks public reference
vectors. It creates no Bitcoin address, transaction, or Bitcoin spending rule.

Source: https://github.com/valargroup/bonsai
Reference vectors pinned to commit `e73a5238a5751795eda335c61302bc4843ee253e`.
The published crate and every transitive dependency are pinned by Cargo.lock.
The crate and reference vectors are Apache-2.0 licensed; retain the included
upstream license and notices.

The browser generates independent CSPRNG secret and public-seed inputs locally.
Only the public key and encrypted backup leave the isolated worker. The tool
does not expose a signing or ordinary Bitcoin fallback API. Each profile's usage
policy is reserved for a single future transaction; actual transaction signing
and key retirement are not implemented in this profile tool.

Compile on a normal supported builder, without changing endpoint protections:

```
rustup toolchain install 1.98.0 --profile minimal --target wasm32-unknown-unknown
cargo test --locked --manifest-path bonsai-wasm/Cargo.toml
cargo build --locked --release --target wasm32-unknown-unknown --manifest-path bonsai-wasm/Cargo.toml
node bonsai-wasm/verify-wasm.mjs bonsai-wasm/target/wasm32-unknown-unknown/release/bonsai_browser_adapter.wasm
```

Native tests verify an upstream public vector, reject a modified signature,
and exercise reference signing/verification with public test inputs. WASM tests
check the reference vector, repeatability, distinct inputs and buffer clearing.
These are correctness/interoperability checks, not a security audit.

Bonsai is an experimental Zcash proposal (ZIP 274), not Bitcoin consensus and
not a NIST-approved deployment. Do not use this adapter to protect real assets.
Rust's upstream seed wiping and explicit transport clearing do not guarantee
physical erasure from browser memory, swap, garbage-collected strings or files.

