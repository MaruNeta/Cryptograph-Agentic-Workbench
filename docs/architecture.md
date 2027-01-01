# Architecture

CAW separates decision-making from calculation and verification. The orchestrator
selects a task contract, a specialist agent produces claims plus tool evidence,
and an independent verifier accepts or rejects the artifact before release.

```mermaid
flowchart LR
    U[User / CLI / MCP] --> O[Orchestrator<br/>Python]
    O --> S[(Persistent state graph)]
    O --> A[Agent specialists]
    A --> T[Tool layer<br/>deterministic / MCP-compatible]
    T --> K[Knowledge packs<br/>per subfield]
    T --> V[Verification gate<br/>contract + recomputation]
    V -->|fail: revision feedback| A
    V -->|pass| R[Released artifact<br/>reports/<run-id>/]
    O --> R
    R --> D[Evaluation dashboard<br/>TypeScript]
```

## Layers

1. **Orchestrator (Python)**
   - Maps a goal/CLI subcommand to a contract.
   - Validates required inputs, selects the agent, and persists a state graph.
   - Runs up to two revision attempts when verification fails.
   - Writes `reports/<run-id>/artifact.json`, `state.json`, and `verification.md`.

2. **Task contracts**
   - Explicit input requirements, output fields/types, success criteria, scope
     limits, and allowed tools.
   - A contract is the agent's operating envelope; out-of-scope claims are
     rejected by the verifier's scope guard.

3. **Specialist agents**
   - `CipherAnalyst` — classical Vigenère/Caesar analysis.
   - `PublicKeyAuditor` — bounded RSA factoring, Wiener, small-e, common modulus.
   - `ImplementationAuditor` — synthetic leakage and padding-oracle mode checks.
   - `ZKCircuitAuditor` — toy R1CS constraints, under-constrained wires, transcript.
   - `PQCMigrator` — static inventory, readiness score, phased plan.
   - `Evaluator` — benchmark execution and measured scoring.
   - `Verifier` — artifact verification as a tool-backed step.

4. **Tool layer**
   - Deterministic functions with JSON schemas; seeded random refinement where
     needed (Vigenère annealing).
   - MCP/JSON-RPC subset: `initialize`, `tools/list`, `tools/call`.
   - Go provides an independent MCP server/CLI for a subset of tools; C and Rust
     components are reference/low-level extensions (see known gaps).

5. **Knowledge layer**
   - Five JSON packs (classical, public-key, ZK, side-channel, PQC) with methods,
     tools, sanity checks, pitfalls, and applicability.
   - Packs are loaded adaptively by subfield and included in artifacts.

6. **Verification layer**
   - Contract coverage: required fields and types.
   - Provenance: evidence keys must be known tools.
   - Recomputation: factual claims are compared with deterministic outputs.
   - Scope guard: prohibited overclaims in summaries.
   - Revision loop: failures are fed back to the agent; the artifact is not
     released unless all checks pass.

## State graph

Each run persists a simple graph: `plan` → `execute` (attempts) → `verify`
(passed/failed) → `release` (completed/blocked). Reports include the final
artifact, verification checks, recomputed values, limitations, and reproduction
commands.

## Language boundaries

- **Python** — orchestration, agents, research tooling, benchmark harness, MCP
  schemas; easiest integration with scientific libraries.
- **Go** — MCP server/CLI and portable tooling; standard library, big-integer RSA.
- **Rust** — performance/memory-sensitive components and custom primitives
  (component included; toolchain status in `docs/known-gaps.md`).
- **C** — reference primitives/KATs and low-level benchmarks
  (component included; toolchain status in `docs/known-gaps.md`).
- **TypeScript** — evaluation dashboard; compiled strict TypeScript.

## Security/legal boundary

All attack/analysis code targets synthetic data, CTF exercises, test vectors, and
authorized systems. There are no remote exploits or production payloads. See
`../legal.md`.