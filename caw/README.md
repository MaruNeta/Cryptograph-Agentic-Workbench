# CAW Python package

`caw/` contains the orchestration, agent contracts, deterministic tools, knowledge
packs, verification gate, benchmark harness, and CLI.

## Install

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

The core package is standard-library only. `pytest` is used by the dev extra.

## Run

```bash
python -m caw --version
python -m caw analyze-cipher --text "..." --max-period 12
python -m caw audit-rsa --n 3233 --e 17 --c 2790
python -m caw audit-zk --demo under-constrained
python -m caw assess-sidechannel --mode sidechannel --key-bits 101101 --traces 600 --noise 0.25
python -m caw plan-pqc-migration --path examples/sample-service
python -m caw run-benchmark --suite synthetic --json
python -m caw verify-artifact reports/<run-id>/artifact.json
python -m caw verify --all
```

After `pip install -e .`, the `caw` console script is available.

## Layout

- `caw/orchestrator.py` — contract selection, persistent state graph, revision loop.
- `caw/agents/` — one class per specialist; each builds claims plus tool evidence.
- `caw/tools/` — deterministic tools and an MCP-compatible JSON-RPC interface.
- `caw/knowledge/*.json` — five structured packs (classical, public-key, ZK, PQC, side-channel).
- `caw/verification.py` — contract coverage, provenance, and recomputation.
- `caw/benchmark.py` — synthetic suite, deterministic vs. baseline policies, measured latency.
- `caw/report.py` — writes `reports/<run-id>/artifact.json`, `state.json`, `verification.md`.
- `caw/selftest.py` — `caw verify --all` checks.

## Design rule

The model/planner proposes; tools compute; the verifier checks. An artifact is
released only when every contract output is present/type-correct and every
factual claim matches a deterministic tool result. Failures trigger up to two
revision attempts, then a failed (non-released) report.

## Tests

```bash
pytest -q
```

The suite covers classical recovery, RSA factoring/Wiener/common modulus, ZK
under-constraint detection, synthetic leakage, PQC inventory/planning, tamper
rejection, CLI behavior, and the 7-task benchmark (expected 7/7).

## Limitations

- Classical tools target Latin-alphabet Vigenère/Caesar-style text.
- RSA factoring is iteration-bounded; a timeout is a negative result, not proof of security.
- ZK checks are toy R1CS-style circuits, not a full SNARK/STARK audit.
- Leakage tests are synthetic single-bit models, not hardware measurements.
- PQC inventory is static text matching; it cannot prove usage or key sizes.
- LLM planning is optional and requires a compatible endpoint; default execution is deterministic.