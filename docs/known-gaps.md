# Known gaps and environment status

This file records what is implemented, what is not, and why. Do not read a
missing component as a security claim.

## Verified in this environment

- Python core: 18 tools, 5 knowledge packs, six specialist agents plus
  evaluator/verifier, contract-driven verification, revision loop, reports.
- Benchmark: 7/7 synthetic tasks (100%), baseline 0/7, measured ~1.4–2.3s per
  full run depending on machine/load.
- `caw verify --all`: 9/9 self-checks passed (including benchmark 7/7 and tamper
  rejection).
- Go MCP server/CLI: `go test ./...` and `go build ./...` pass; MCP
  initialize/tools-list/tools-call smoke test passes; CLI audit of 3233 decrypts.
- TypeScript dashboard: `npm install` and `npm run build` (strict `tsc`) pass.
- Rust: `crates/crypto-core` — `cargo test --release` 3/3 passed and
  `cargo build --release` succeeds.
- C: `c/primitive-reference/` — AES-128 source, Makefile, and FIPS-197 KAT are
  included, but the component is **not built/verified in this environment**
  (`zig cc` hangs; no gcc/clang/make). No C verification claim; run `make test`
  on a host with GCC/Clang.

## Documented gaps / not verified here

- **C KAT:** source/Makefile/FIPS-197 vector included, but not built here. Use
  `gcc/clang` + `make test` on a supported host; a successful build is required
  before treating the C primitive as verified. The Python/Go paths do not depend
  on C.
- **Public benchmarks:** CryptanalysisBench/CTFTiny are not downloaded; their
  names are accepted as aliases for the bundled synthetic suite. No public data
  licensing or reproduction is claimed.
- **LLM integration:** optional OpenAI-compatible client/planner is provided, but
  the default is deterministic. Live model calls, model version pinning, and
  provider-specific behavior are not exercised here.
- **ZK:** toy R1CS-style circuit/transcript checks only; no SNARK/STARK prover/
  verifier, trusted setup, or real circuit audit.
- **Side channels:** synthetic single-bit Hamming-weight model and in-process
  padding-oracle mode simulation; no hardware measurements, remote oracles, or
  timing attacks.
- **PQC:** static identifier inventory and a transparent weighted score; no
  binary/encoded identifiers, key-size verification, data-flow analysis, or
  compliance certification. Readiness scores are policy-defined.
- **RSA:** factoring and Wiener are bounded/algorithmic; a negative result is
  not proof of security. No production keys, common-prime attacks beyond the
  implemented common-modulus case, or side-channel RSA attacks.
- **Classical crypto:** Latin-alphabet Vigenère/Caesar-style text; modern
  ciphers, encodings, and non-English languages are out of scope.
- **Dashboard:** strict TypeScript build is verified; interactive browser behavior
  and report-loading UX are not exhaustively browser-tested here.
- **Go:** standard-library-only subset; factoring is bounded, and the inventory
  pattern set is smaller than Python's. No MCP resource/prompt/completion
  extensions beyond tools/list and tools/call.
- **Remote/prod use:** none of the attack tools contact remote systems. All use
  is limited to authorized/CTF/synthetic environments.

## How to close a gap

- Rust/C: install the toolchain, run `cargo test`/`cargo test` in the C component
  (or `make test` with a C compiler), and record the result in this file.
- Public benchmarks: vendor the data under its license, add a task adapter, and
  document provenance/limits; do not imply reproduction without the data.
- LLM: pin model/version/endpoint, record outputs, and keep deterministic tools
  authoritative; add regression tests for planner outputs.