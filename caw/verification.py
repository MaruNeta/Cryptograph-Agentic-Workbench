"""Independent verification gate: contract coverage + deterministic recomputation.

The verifier does not trust an agent's prose.  It checks required output fields,
types, tool provenance, and recomputed values from the tool layer.  A mismatch
fails the artifact and triggers an agent revision in the orchestrator.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional

from .contracts import get_contract
from .tools.registry import TOOL_SCHEMAS, call_tool, run_tool
from .types import VerificationCheck, VerificationReport


def _type_ok(value: Any, expected: type) -> bool:
    if expected is bool:
        return isinstance(value, bool)
    if expected is int:
        return isinstance(value, int) and not isinstance(value, bool)
    if expected is float:
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected is str:
        return isinstance(value, str)
    if expected is list:
        return isinstance(value, list)
    if expected is dict:
        return isinstance(value, dict)
    return True


def _approx(a: Any, b: Any, tol: float = 1e-6) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def _result(artifact: Dict[str, Any], contract_name: str) -> VerificationReport:
    checks: List[VerificationCheck] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append(VerificationCheck(name=name, status="pass" if ok else "fail", detail=detail))

    claims = artifact.get("claims") or {}
    evidence = artifact.get("evidence") or {}
    contract = get_contract(contract_name or artifact.get("contract", ""))

    # 1. Contract coverage: every declared output must exist with the right type.
    for field, expected in contract.output_required.items():
        if field == "evidence":
            value = evidence
            label = "evidence"
        else:
            value = claims.get(field)
            label = f"claims.{field}"
        if value is None:
            add(f"coverage:{label}", False, "missing required output")
        elif not _type_ok(value, expected):
            add(f"coverage:{label}", False, f"expected {expected.__name__}, got {type(value).__name__}")
        else:
            add(f"coverage:{label}", True, f"present with type {expected.__name__}")

    # 2. Provenance: evidence keys must be known deterministic tools.
    unknown = sorted(set(evidence) - set(TOOL_SCHEMAS))
    add("provenance:known_tools", not unknown, f"unknown evidence tools: {unknown}" if unknown else "all evidence keys are known tools")

    # 3. Recompute factual claims against tool output.
    if contract.name == "analyze-cipher":
        crack = evidence.get("crack_vigenere")
        if not crack or not isinstance(crack, dict):
            add("recompute:crack_vigenere", False, "missing crack_vigenere evidence")
        else:
            for claim_field, tool_field in (("plaintext", "plaintext"), ("key", "key"), ("period", "period")):
                if claim_field in claims:
                    add(
                        f"recompute:{claim_field}",
                        claims.get(claim_field) == crack.get(tool_field),
                        f"claim={claims.get(claim_field)!r} tool={crack.get(tool_field)!r}",
                    )
            add("recompute:ok", crack.get("ok") is True or claims.get("method") == "none", "crack tool status is consistent")

    elif contract.name == "audit-rsa":
        audit = evidence.get("rsa_audit")
        if audit and isinstance(audit, dict):
            for claim_field, tool_field in (
                ("factors", "factors"),
                ("private_exponent", "private_exponent"),
                ("decrypted", "decrypted"),
                ("attack", "attack"),
                ("verified", "verified"),
                ("phi", "phi"),
            ):
                if claim_field in claims:
                    same = claims.get(claim_field) == audit.get(tool_field)
                    if claim_field in ("private_exponent", "decrypted", "phi") and claims.get(claim_field) is None:
                        same = audit.get(tool_field) is None
                    add(f"recompute:{claim_field}", same, f"claim={claims.get(claim_field)!r} tool={audit.get(tool_field)!r}")
        else:
            add("recompute:rsa_audit", False, "missing rsa_audit evidence")
        factors = evidence.get("factor_modulus")
        if factors and isinstance(factors, dict) and "factors" in claims and not (audit and audit.get("factors")):
            add("recompute:factor_modulus", claims["factors"] == factors.get("factors"), "factor list mismatch")

    elif contract.name == "audit-zk":
        result = evidence.get("verify_zk_circuit")
        if not result or not isinstance(result, dict):
            add("recompute:verify_zk_circuit", False, "missing verify_zk_circuit evidence")
        else:
            add("recompute:valid", claims.get("valid") == result.get("valid"), "validity mismatch")
            if "under_constrained" in claims:
                add("recompute:under_constrained", claims["under_constrained"] == result.get("under_constrained"), "under-constrained list mismatch")
            if "challenge_ok" in claims:
                add("recompute:challenge_ok", claims.get("challenge_ok") == result.get("challenge_ok"), "challenge result mismatch")

    elif contract.name == "assess-sidechannel":
        sc = evidence.get("run_side_channel_leakage_test")
        pad = evidence.get("check_padding_oracle")
        if sc:
            add("recompute:leakage_detected", claims.get("leakage_detected") == sc.get("leakage_detected"), "leakage mismatch")
            if "max_correlation" in claims and not _approx(claims["max_correlation"], sc.get("max_correlation"), 1e-9):
                add("recompute:max_correlation", False, "correlation mismatch")
            if "leakage_bits" in claims:
                add("recompute:leakage_bits", claims["leakage_bits"] == sc.get("leakage_bits"), "leakage bit list mismatch")
        if pad:
            add("recompute:padding_oracle_leaks", claims.get("padding_oracle_leaks") == pad.get("oracle_leaks"), "padding oracle mismatch")
        if not sc and not pad:
            add("recompute:evidence", False, "missing side-channel or padding evidence")

    elif contract.name == "plan-pqc-migration":
        inv = evidence.get("inventory_crypto_algorithms")
        comp = evidence.get("compare_pqc_readiness")
        plan = evidence.get("plan_pqc_migration")
        if inv and isinstance(inv, dict):
            add("recompute:inventory_count", claims.get("inventory_count") == inv.get("count"), "inventory count mismatch")
        else:
            add("recompute:inventory", False, "missing inventory evidence")
        if comp and isinstance(comp, dict):
            add("recompute:readiness_score", _approx(claims.get("readiness_score"), comp.get("readiness_score")), "readiness score mismatch")
        else:
            add("recompute:readiness", False, "missing readiness evidence")
        if plan and isinstance(plan, dict):
            add("recompute:phases", len(claims.get("phases") or []) == len(plan.get("phases") or []), "phase count mismatch")
        else:
            add("recompute:plan", False, "missing plan evidence")

    elif contract.name == "run-benchmark":
        result = evidence.get("run_benchmark")
        if not result or not isinstance(result, dict):
            add("recompute:run_benchmark", False, "missing run_benchmark evidence")
        else:
            score_ok = _approx(claims.get("score"), result.get("score"))
            add("recompute:score", score_ok, "score matches benchmark result" if score_ok else "score mismatch")
            total_ok = claims.get("total") == result.get("total")
            add("recompute:total", total_ok, "total matches benchmark result" if total_ok else "total mismatch")
            if "duration_seconds" in claims and not _approx(claims["duration_seconds"], result.get("duration_seconds"), 0.001):
                add("recompute:duration", False, "duration mismatch")

    elif contract.name == "verify-artifact":
        add("recompute:verification_result", isinstance(claims.get("valid"), bool) and isinstance(claims.get("checks"), list), "verification output shape is valid")

    # 4. Scope guard: obvious overclaims are rejected.
    summary = str(claims.get("summary", "")).lower()
    overclaim_terms = ["all production systems", "proves every", "zero risk", "breaks all"]
    add("scope:no_overclaim", not any(term in summary for term in overclaim_terms), "summary contains a prohibited overclaim" if any(term in summary for term in overclaim_terms) else "summary is within scope")

    valid = all(c.status != "fail" for c in checks)
    recomputed = {
        name: check.status == "pass"
        for name, check in ((c.name, c) for c in checks)
        if name.startswith("recompute:")
    }
    notes = list(artifact.get("limitations") or [])
    if not valid:
        notes.append("Verification failed; do not release the artifact until revised or marked as a negative result.")
    return VerificationReport(valid=valid, checks=checks, recomputed=recomputed, notes=notes)


def _verify_object(artifact: Dict[str, Any], contract_name: str | None = None) -> Dict[str, Any]:
    report = _result(artifact, contract_name or artifact.get("contract", ""))
    return {
        "valid": report.valid,
        "summary": "artifact satisfies contract and deterministic evidence" if report.valid else "artifact failed verification",
        "checks": [check.__dict__ for check in report.checks],
        "recomputed": report.recomputed,
        "notes": report.notes,
        "artifact_agent": artifact.get("agent"),
        "artifact_contract": artifact.get("contract"),
    }


def verify_artifact(
    artifact_path: str | Path | None = None,
    artifact: Dict[str, Any] | None = None,
    contract_name: str | None = None,
) -> Dict[str, Any]:
    """Tool entry point: verify a saved artifact JSON or an in-memory artifact."""

    if artifact is None and isinstance(artifact_path, dict):
        artifact = artifact_path
        artifact_path = None
    if artifact is None:
        if artifact_path is None:
            raise ValueError("artifact_path or artifact is required")
        artifact = json.loads(Path(artifact_path).read_text(encoding="utf-8"))
    if not isinstance(artifact, dict):
        raise ValueError("artifact must be a JSON object")
    return _verify_object(artifact, contract_name)


def verify_file(path: str | Path) -> Dict[str, Any]:
    return verify_artifact(artifact_path=path)