# Methodology and research basis

This document records the design inputs and evaluation logic. The brief for CAW
cites the following research threads; they are used as architectural motivation,
not as claims re-measured by this repository.

## Research themes

1. **Verified cryptanalysis as a benchmark problem.** CryptanalysisBench (191
   tasks, 6 primitive families) is cited as reporting frontier-model success of
   65–86% on Tier 1 schemes and new attacks on SpoC AEAD; AICrypto is cited as
   showing strong concept/proof routine performance but weaker multi-step
   abstract reasoning. These findings motivate automatic pass/fail verification
   rather than prose-only grading.
2. **Multi-agent architectures with explicit contracts.** MechCrypto is cited as
   a mature persistent graph-structured framework (119 NGCC candidates, 115 main
   findings, 23 Critical). The design implication is task contracts, typed
   provenance, per-subdomain knowledge packs, and an independent verification
   gate.
3. **Model decides/explains; code computes.** Vigenère-Squad is cited for using
   LLMs to choose/explain while deterministic tools compute IC, Kasiski, Friedman,
   χ², and annealing; SCA-GPT is cited for RAG plus SCA tools (91.0% accuracy with
   DeepSeek V3, 76% test-time reduction); zkao is cited for professional audit
   practice and finding bugs in ZK circuits/proof systems/code.
4. **Two-dimensional taxonomy.** Protocols (MCP, A2A, ACP, ANP) and core
   primitives (MPC, HE, ZKP, PQC) with criteria for interpretability, robustness,
   scalability, PQC readiness, and proof overhead.
5. **Tool ecosystem and limits.** Python (`cryptography`, PyNaCl, SageMath, z3,
   angr), Rust (RustCrypto, libsecp256k1), Go (`crypto/aes`, `crypto/cipher`,
   cloudflare/circl), C references, TypeScript dashboards, and MCP servers
   (maknoon, pqc-posture-mcp, CyberChef-MCP). Known limits include authority
   hallucination, reasoning hallucination, inconsistency across proof/complexity/
   code/literature, and the need for expert validation.

## Design decisions

- **Contract-driven agents.** Each agent declares inputs, outputs, success
  criteria, scope limits, and allowed tools. The verifier rejects out-of-scope
  or unsupported claims.
- **Typed cross-artifact provenance.** Evidence keys are tool names; factual
  claims are compared against tool outputs. Artifacts record limitations and
  knowledge packs.
- **Adaptive knowledge packs.** Five packs provide methods, tool bindings, sanity
  checks, pitfalls, and applicability; the orchestrator/agents load the relevant
  subfield.
- **Independent verification gate.** Contract coverage + provenance +
  recomputation + scope guard. Failures feed a bounded revision loop.
- **Reproducibility.** Deterministic default execution, seeded annealing, pinned
  suite/task files, recorded versions/durations, and per-case `run.sh` scripts.
  Optional LLM planning is explicit and falls back to deterministic planning.

## Benchmark methodology

- **Synthetic tasks** have deterministic inputs and expected values generated
  from the same primitives (or from known test vectors). This avoids dependence
  on a public benchmark download and allows exact scoring.
- **Two policies:** deterministic CAW agents and a naive baseline (no attack /
  assume valid / assume no leakage). The baseline is intentionally weak; it
  demonstrates the need for the verification and attack pipeline, not a SOTA
  comparison.
- **Scoring:** a task is correct only if the checker passes and the independent
  gate accepts the artifact. Aggregate score, tier scores, and measured latency
  are reported. Baseline scores are reported separately.
- **Verification:** the harness runs the same gate as production runs, so a
  plausible-looking but unsupported claim cannot score as correct.
- **Limits:** 7 tasks, synthetic data, no human expert review, no public benchmark
  replication, and no statistical confidence intervals. Treat results as a
  smoke/plumbing measure, not a generalization claim.

## Reproducibility controls

- Python core: standard library; pinned suite/task JSON; deterministic seeds.
- Go: standard library; `go test`; fixed test vectors.
- TypeScript: strict `tsc`; compiled dashboard.
- C/Rust: KAT/unit tests when a toolchain is available (see known gaps).
- Runs record timestamps, durations, scores, checks, and paths; optional LLM
  model/endpoint metadata should be recorded by the operator when enabled.

## Threat model / limitations

The system is an audit/research workbench, not a guarantee of security. It can
misidentify algorithm usage, miss encoded/binary identifiers, or be fooled by
bad tool implementations. LLM planning can hallucinate contracts; the deterministic
fallback and verification gate are intended to contain that, but a human should
review high-impact findings. Crypto implementation choices, key management, and
deployment remain out of scope.