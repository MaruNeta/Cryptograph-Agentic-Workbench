# Cryptographic Agent Workbench (CAW)

Multi-agent, multi-language workbench for cryptographic analysis that is verified.

CAW separates what the LLM decides and explains from what code computes and verifies. Every agent works under an explicit task contract, and every artifact passes a verification gate before release.

## Fitur

- Orkestrasi multi-agent dengan state graph persisten dan task contract.
- Agen spesialis: CipherAnalyst, PublicKeyAuditor, ImplementationAuditor, ZKCircuitAuditor, PQCMigrator, Evaluator (plus a Verifier agent/tool boundary).
- Tool layer deterministik yang kompatibel dengan MCP: factoring, Wiener, padding-oracle check, leakage test, ZK circuit check, PQC inventory, and more (18 tools total).
- Knowledge pack per subbidang: klasik, public-key, ZK, PQC, side-channel.
- Verification gate independen: evidential soundness + contract coverage.
- Lintas bahasa: Python (orkestrasi), Rust (komponen performa, reference), Go (MCP server/CLI), C (primitif referensi/KAT), TypeScript (dashboard evaluasi).
- Harness evaluasi untuk CryptanalysisBench/CTFTiny atau task sintetis setara.
- Reproducibility: seed, pin dependency, dan skrip reproduce/<case>/run.sh.

## Arsitektur

```
┌─────────────┐ ┌──────────────────────┐ ┌──────────────┐
│ Orchestrator│────▶│ Agen Spesialis │────▶│ Tool Layer │
│ (Python) │ │ (contract-driven) │ │ (MCP/Python) │
└─────────────┘ └──────────────────────┘ └──────────────┘
│ │ │
▼ ▼ ▼
┌─────────────┐ ┌──────────────────────┐ ┌──────────────┐
│ Knowledge │◀────│ Verification Gate │◀────│ Artifacts │
│ Packs │ │ (independen) │ │ (proof, code)│
└─────────────┘ └──────────────────────┘ └──────────────┘
```

See `docs/architecture.md` for the full Mermaid diagram, layer responsibilities,
state graph, and language boundaries.

## Prasyarat

- Python ≥ 3.11
- Rust ≥ 1.75 (jika membangun komponen Rust)
- Go ≥ 1.22 (jika membangun MCP server/CLI)
- GCC/Clang (jika membangun primitif C)
- Node.js ≥ 20 (jika membangun dashboard TypeScript)
- SageMath (opsional, untuk PublicKeyAuditor lanjutan)
- z3-solver (Python package)
- Docker (opsional, untuk menjalankan tool dalam sandbox)

The core Python path is standard-library only; `z3-solver`/SymPy/PyCryptodome are
optional for extended workflows.

## Instalasi

### 1. Clone dan siapkan lingkungan Python

```bash
git clone https://github.com/<username>/cryptographic-agent-workbench.git
cd cryptographic-agent-workbench

python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install --upgrade pip
pip install -e ".[dev]"

pip install z3-solver sympy pycryptodome cryptography

# SageMath (opsional; instal via sistem atau conda)
# conda install -c conda-forge sage

cd crates/crypto-core
cargo build --release
cargo test
cd ../..

cd go/caw-mcp
go mod download
go build -o ../../bin/caw-mcp ./...
cd ../..

cd c/primitive-reference
make
make test
cd ../..

cd web/dashboard
npm install
npm run build
cd ../..
```

If a toolchain is unavailable, skip that component; the Python/Go/TS paths do not
require Rust/C. See `docs/known-gaps.md` for the exact environment status.

### 2. Konfigurasi model (opsional)

Contoh: penyedia kompatibel OpenAI (lokal via Ollama)

```bash
CAW_LLM_BASE_URL=http://localhost:11434/v1
CAW_LLM_API_KEY=ollama
CAW_LLM_MODEL=deepseek-r1:32b
```

Atau penyedia lain

```bash
# CAW_LLM_BASE_URL=https://api.openai.com/v1
# CAW_LLM_API_KEY=sk-...
# CAW_LLM_MODEL=gpt-5.5
```

LLM planning is optional. By default CAW runs deterministically; set
`CAW_USE_LLM_PLAN=0` to force deterministic planning when a base URL is present.

```bash
caw --version
caw verify --all
```

## Quickstart

# Analisis cipher klasik

```bash
caw analyze-cipher --text "LXFOPVEFRNHR" --alphabet upper
```

This short demo string may be too short for reliable key recovery; for a real
recovery use a longer text or the benchmark case:

```bash
caw analyze-cipher --text "<long ciphertext>" --max-period 12
```

# Audit RSA sederhana (test vector)

```bash
caw audit-rsa --n 3233 --e 17 --c 2790
```

# Rencana migrasi PQC untuk direktori kode

```bash
caw plan-pqc-migration --path ./examples/sample-service
```

# Jalankan benchmark pada subset task

```bash
caw run-benchmark --suite cryptanalysisbench --tier 1 --limit 10
```

# Verifikasi artefak dari sebuah run

```bash
caw verify-artifact reports/<run-id>/artifact.json
```

Other useful commands: `caw audit-zk --demo under-constrained`,
`caw assess-sidechannel --mode padding --oracle-mode error_detail`,
`caw tools`, and `caw verify --all`.

## Repository structure

```text
cryptographic-agent-workbench/
├── caw/                    # Python package: orchestrator, agents, knowledge packs
├── crates/crypto-core/     # Rust component (reference/performance)
├── go/caw-mcp/             # MCP server + CLI Go
├── c/primitive-reference/  # C primitives + known-answer test
├── web/dashboard/          # Dashboard TypeScript
├── tools/                  # Tool documentation and schemas
├── benchmarks/             # Harness evaluasi + synthetic tasks
├── reproduce/              # Skrip reproduksi per kasus
├── docs/                   # Arsitektur, verifikasi, metodologi, known gaps
├── examples/sample-service # Static PQC inventory example
├── tests/                  # pytest suite
├── legal.md                # Batas hukum dan etika
├── pyproject.toml
└── README.md
```

## Status verifikasi eksekusi

- Python core: 18 deterministic tools, 5 knowledge packs, 7/7 benchmark tasks
  (100%), baseline 0/7, self-test 9/9 (`caw verify --all`).
- Go: `go test ./...` and `go build ./...` pass; MCP smoke test passes.
- TypeScript: `npm run build` (strict `tsc`) passes.
- Rust: `cargo test --release` 3/3 and `cargo build --release` pass.
- C: source/Makefile/FIPS-197 KAT included, but not built in this environment
  (`zig cc` hangs; no gcc/clang/make). No C verification claim; run `make test`
  on a host with GCC/Clang.

Run `caw verify --all` after installation for the current environment's checks.

## Keterbatasan

- Classical tools target Latin-alphabet Vigenère/Caesar-style text; modern
  ciphers/protocols are out of scope.
- RSA factoring is bounded; a timeout/negative result is not proof of security.
- ZK checks are toy R1CS-style circuits, not full SNARK/STARK audits.
- Leakage tests are synthetic; padding-oracle checks are in-process simulations.
- PQC inventory is static text matching, not proof of usage or key sizes.
- Public benchmarks are not bundled; `cryptanalysisbench`/`ctftiny` are aliases
  for the bundled synthetic suite.
- The system is not a substitute for expert review, formal verification, or
  certified testing. See `docs/known-gaps.md` and `legal.md`.

## Legal

Use only on synthetic/CTF/test data or systems you own or are explicitly
authorized to test. See `legal.md`.