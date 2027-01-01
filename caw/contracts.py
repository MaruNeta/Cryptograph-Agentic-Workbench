"""Task contracts for CAW agents.

A contract is the agent's operating envelope.  The verification gate treats a
missing output, a type error, or a mismatch with deterministic evidence as a
failed artifact, never as a model's opinion.
"""

from __future__ import annotations

from .types import Contract

CONTRACTS: dict[str, Contract] = {
    "analyze-cipher": Contract(
        name="analyze-cipher",
        agent="CipherAnalyst",
        description="Analyze a classical cipher text (Vigenère or Caesar) and recover a plaintext/key when possible.",
        input_required=["text"],
        output_required={
            "plaintext": str,
            "method": str,
            "confidence": float,
            "evidence": dict,
        },
        success_criteria=[
            "The recovered plaintext agrees with the deterministic crack_vigenere output.",
            "The reported period/key agrees with the same tool output.",
            "The analysis states its alphabet, length limits, and residual uncertainty.",
        ],
        scope_limits=[
            "Classical substitution/transposition/Vigenère on the Latin alphabet.",
            "No claims about modern ciphers, protocols, or real-world systems.",
        ],
        tools=[
            "crack_vigenere",
            "index_of_coincidence",
            "kasiski_examination",
            "friedman_estimate",
            "chi_squared",
        ],
    ),
    "audit-rsa": Contract(
        name="audit-rsa",
        agent="PublicKeyAuditor",
        description="Audit a synthetic RSA public key and optional ciphertext: factor the modulus, test Wiener/small-e/common-modulus attacks, and decrypt when the private exponent is recovered.",
        input_required=["n", "e"],
        output_required={
            "attack": str,
            "summary": str,
            "verified": bool,
            "evidence": dict,
        },
        success_criteria=[
            "Factor results are recomputed and consistent with factor_modulus/rsa_audit.",
            "If a private exponent is reported, e*d mod phi == 1 and re-encryption is verified.",
            "If no factor is found, the artifact says so and gives computational limits instead of guessing.",
        ],
        scope_limits=[
            "Synthetic/test-key RSA only; no attacks against deployed production keys.",
            "Factoring is bounded by the configured iteration limit.",
        ],
        tools=[
            "factor_modulus",
            "rsa_audit",
            "wiener_attack",
            "small_exponent_attack",
            "common_modulus_attack",
        ],
    ),
    "audit-zk": Contract(
        name="audit-zk",
        agent="ZKCircuitAuditor",
        description="Check a small arithmetic circuit/witness for constraint satisfaction, under-constrained signals, and a Fiat-Shamir transcript binding.",
        input_required=[],
        output_required={
            "valid": bool,
            "summary": str,
            "evidence": dict,
        },
        success_criteria=[
            "Validity matches verify_zk_circuit exactly.",
            "Under-constrained signals are listed explicitly.",
            "A supplied transcript challenge is recomputed and reported.",
        ],
        scope_limits=[
            "Toy R1CS-style arithmetic circuits over a prime field; not a substitute for a full zk-SNARK audit.",
            "No claim about trusted setup, protocol security, or real circuit complexity.",
        ],
        tools=["verify_zk_circuit"],
    ),
    "assess-sidechannel": Contract(
        name="assess-sidechannel",
        agent="ImplementationAuditor",
        description="Run a synthetic leakage-detection test (single-bit Hamming-weight model) and a PKCS#1 v1.5 padding-oracle mode check on explicitly labeled simulations.",
        input_required=["mode"],
        output_required={
            "leakage_detected": bool,
            "summary": str,
            "evidence": dict,
        },
        success_criteria=[
            "The reported leakage result matches the deterministic tool output.",
            "Simulation-only results are labeled as synthetic; no production device claim is made.",
            "Padding-oracle results identify the oracle mode and the exact test distinction.",
        ],
        scope_limits=[
            "Synthetic traces and in-process simulated oracles only.",
            "No physical measurements, no remote target, no production implementation audit.",
        ],
        tools=["run_side_channel_leakage_test", "check_padding_oracle"],
    ),
    "plan-pqc-migration": Contract(
        name="plan-pqc-migration",
        agent="PQCMigrator",
        description="Inventory cryptographic algorithm identifiers in a directory, score PQC readiness, and produce a phased migration plan.",
        input_required=["path"],
        output_required={
            "inventory_count": int,
            "readiness_score": float,
            "phases": list,
            "evidence": dict,
        },
        success_criteria=[
            "Inventory entries are grounded in file/line matches from inventory_crypto_algorithms.",
            "The readiness score matches compare_pqc_readiness.",
            "The plan includes priority, action, and exit criteria for each phase.",
        ],
        scope_limits=[
            "Static text/identifier inventory; it cannot prove usage, key sizes, or data flows.",
            "No claim that a codebase is actually quantum-safe.",
        ],
        tools=[
            "inventory_crypto_algorithms",
            "compare_pqc_readiness",
            "plan_pqc_migration",
        ],
    ),
    "run-benchmark": Contract(
        name="run-benchmark",
        agent="Evaluator",
        description="Run the synthetic benchmark suite with deterministic and baseline policies, score tasks, and report aggregate accuracy/latency.",
        input_required=["suite"],
        output_required={
            "score": float,
            "total": int,
            "duration_seconds": float,
            "evidence": dict,
        },
        success_criteria=[
            "Scores are computed from recorded task results, not asserted.",
            "Duration is measured, not estimated.",
            "Baseline comparison is included when available.",
        ],
        scope_limits=["Synthetic benchmark tasks and the bundled small suite; no public-benchmark download is required."],
        tools=["run_benchmark"],
    ),
    "verify-artifact": Contract(
        name="verify-artifact",
        agent="Verifier",
        description="Independently verify a saved agent artifact against its contract and deterministic tool evidence.",
        input_required=["artifact_path"],
        output_required={
            "valid": bool,
            "summary": str,
            "checks": list,
            "evidence": dict,
        },
        success_criteria=[
            "Every contract output field is present and type-correct.",
            "Factual claims match recomputed evidence.",
            "The result is written as a reusable verification report.",
        ],
        scope_limits=["Verification of CAW artifacts only; it is not a formal proof system."],
        tools=["verify_artifact"],
    ),
}


def get_contract(name: str) -> Contract:
    try:
        return CONTRACTS[name]
    except KeyError as exc:
        raise KeyError(f"Unknown contract/command: {name}") from exc