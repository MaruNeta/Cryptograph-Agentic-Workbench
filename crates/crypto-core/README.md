# Rust component: `crypto-core`

Small deterministic reference library for classical ciphers and a Wiener-attack
helper. It is not a production cryptography crate.

## Build/test

```bash
cd crates/crypto-core
cargo test
cargo build --release
```

Expected: Vigenère round-trip, index-of-coincidence English/random distinction,
and Wiener recovery of a small private exponent (p=1000003, q=1000033, d=127 or
the smallest valid nearby odd d) all pass.

## API

- `vigenere_encrypt(text, key)` / `vigenere_decrypt(text, key)` — ASCII A–Z,
  preserving case and non-letters.
- `index_of_coincidence(text)` — normalized IC over A–Z.
- `wiener_attack(e, n) -> Option<(d, p, q)>` — continued-fraction attack for
  small private exponents; validates p/q primality and `e*d ≡ 1 (mod φ(n))`.

## Limitations

- Reference-only: no constant-time/side-channel guarantees, no padding/AEAD,
  no large-integer arithmetic beyond `u64`/`u128`, and no production key
  management.
- Factoring/primorial checks are suitable for test parameters, not real RSA
  moduli.
- This component is independent of the Python/Go orchestration path.