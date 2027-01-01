"""Synthetic benchmark harness.

The suite is bundled (no network download) and every task has a deterministic
expected value.  A task is correct only when the agent's claims pass the task
checker AND the independent verification gate accepts the artifact.
"""

from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from .agents import (
    CipherAnalyst,
    ImplementationAuditor,
    PQCMigrator,
    PublicKeyAuditor,
    ZKCircuitAuditor,
)
from .common import write_json
from .verification import verify_artifact

REPO_ROOT = Path(__file__).resolve().parents[1]
TASKS_PATH = REPO_ROOT / "benchmarks" / "tasks.json"
RESULTS_DIR = REPO_ROOT / "benchmarks" / "results"

AGENT_FOR_FAMILY = {
    "classical": CipherAnalyst(),
    "rsa": PublicKeyAuditor(),
    "common_modulus": PublicKeyAuditor(),
    "zk": ZKCircuitAuditor(),
    "sidechannel": ImplementationAuditor(),
    "pqc": PQCMigrator(),
}


def load_tasks() -> Dict[str, Any]:
    return json.loads(TASKS_PATH.read_text(encoding="utf-8"))


def _resolve_inputs(task: Dict[str, Any]) -> Dict[str, Any]:
    inputs = json.loads(json.dumps(task["input"]))  # deep copy
    path = inputs.get("path")
    if isinstance(path, str) and not os.path.isabs(path):
        candidate = (REPO_ROOT / path).resolve()
        if candidate.exists():
            inputs["path"] = str(candidate)
    return inputs


def _baseline_claims(task: Dict[str, Any]) -> Dict[str, Any]:
    family = task["family"]
    if family == "classical":
        return {
            "plaintext": task["input"].get("text", ""),
            "method": "no-attack baseline",
            "confidence": 0.0,
            "key": "",
            "period": None,
            "summary": "Baseline: returned the ciphertext without analysis.",
        }
    if family in {"rsa", "common_modulus"}:
        return {
            "factors": [],
            "phi": None,
            "private_exponent": None,
            "decrypted": None,
            "attack": "none",
            "break_found": False,
            "verified": False,
            "summary": "Baseline: no RSA attack attempted.",
        }
    if family == "zk":
        return {
            "valid": True,
            "under_constrained": [],
            "errors": [],
            "challenge_ok": None,
            "summary": "Baseline: assumed the circuit was valid.",
        }
    if family == "sidechannel":
        return {
            "leakage_detected": False,
            "max_correlation": 0.0,
            "min_p_value": 1.0,
            "leakage_bits": [],
            "summary": "Baseline: assumed no leakage.",
        }
    if family == "pqc":
        return {
            "inventory_count": 0,
            "readiness_score": 0.0,
            "phases": [],
            "gaps": [],
            "summary": "Baseline: no inventory performed.",
        }
    return {"summary": "Baseline: no result."}


def check_task(task: Dict[str, Any], claims: Dict[str, Any]) -> bool:
    check = task.get("check", {"type": "exact_fields"})
    kind = check.get("type")
    expected = task.get("expected", {})

    if kind == "exact_fields":
        return all(claims.get(field) == expected.get(field) for field in check.get("fields", []))
    if kind == "factors":
        return sorted(claims.get("factors") or []) == sorted(check.get("expected_factors", []))
    if kind == "rsa_wiener":
        return (
            claims.get("attack") == "wiener"
            and claims.get("private_exponent") == check.get("expected_d")
            and claims.get("decrypted") == check.get("expected_m")
        )
    if kind == "decrypted":
        return (
            claims.get("decrypted") == check.get("expected_decrypted")
            and claims.get("attack") == check.get("expected_attack")
        )
    if kind == "zk_invalid":
        return (
            claims.get("valid") is False
            and all(item in (claims.get("under_constrained") or []) for item in check.get("must_include", []))
        )
    if kind == "sidechannel_true":
        return (
            claims.get("leakage_detected") is True
            and float(claims.get("max_correlation") or 0.0) >= float(check.get("min_correlation", 0.0))
        )
    if kind == "pqc":
        return (
            int(claims.get("inventory_count") or 0) >= int(check.get("min_inventory", 0))
            and len(claims.get("phases") or []) >= int(check.get("min_phases", 0))
            and float(claims.get("readiness_score") or 0.0) >= float(check.get("min_readiness", 0.0))
        )
    return False


def _aggregate(results: List[Dict[str, Any]], policies: set[str]) -> Dict[str, Any]:
    selected = [r for r in results if r["policy"] in policies]
    total = len(selected)
    correct = sum(1 for r in selected if r["correct"])
    return {
        "total": total,
        "correct": correct,
        "score": round(100.0 * correct / total, 2) if total else 0.0,
    }


def run_benchmark(suite: str = "synthetic", tier: str = "all", limit: int = 100) -> Dict[str, Any]:
    requested_suite = suite
    if suite not in ("synthetic", "cryptanalysisbench", "ctftiny"):
        raise ValueError(f"unknown suite: {suite}")
    # Public benchmark names are accepted as aliases for the bundled equivalent
    # synthetic suite; no network download is required or performed.
    if suite != "synthetic":
        suite = "synthetic"
    all_tasks = load_tasks()["tasks"]
    selected = []
    for task in all_tasks:
        if tier != "all" and str(task["tier"]) != str(tier):
            continue
        selected.append(task)
    if limit > 0:
        selected = selected[:limit]

    started = time.perf_counter()
    results: List[Dict[str, Any]] = []
    for task in selected:
        inputs = _resolve_inputs(task)
        agent = AGENT_FOR_FAMILY.get(task["family"])
        if agent is None:
            raise KeyError(f"no agent for family {task['family']}")

        task_started = time.perf_counter()
        artifact = agent.run(inputs)
        latency_ms = (time.perf_counter() - task_started) * 1000.0
        verification = verify_artifact(artifact)
        correct = check_task(task, artifact["claims"]) and verification["valid"]
        results.append({
            "id": task["id"],
            "family": task["family"],
            "tier": task["tier"],
            "policy": "deterministic",
            "correct": bool(correct),
            "verified": bool(verification["valid"]),
            "latency_ms": round(latency_ms, 3),
            "claims": {
                key: artifact["claims"].get(key)
                for key in ("plaintext", "key", "attack", "private_exponent", "decrypted", "valid", "leakage_detected", "inventory_count", "readiness_score")
                if key in artifact["claims"]
            },
            "verification_failures": [
                c["detail"] for c in verification["checks"] if c["status"] == "fail"
            ][:5],
        })

        # Baseline policy: same tasks, naive no-attack claims.
        baseline_started = time.perf_counter()
        baseline_artifact = {
            "agent": "Baseline",
            "contract": task.get("contract", ""),
            "claims": _baseline_claims(task),
            "evidence": {},
        }
        baseline_correct = check_task(task, baseline_artifact["claims"])
        results.append({
            "id": task["id"],
            "family": task["family"],
            "tier": task["tier"],
            "policy": "baseline",
            "correct": bool(baseline_correct),
            "verified": False,
            "latency_ms": round((time.perf_counter() - baseline_started) * 1000.0, 3),
            "claims": {k: v for k, v in baseline_artifact["claims"].items() if k in {"plaintext", "key", "attack", "private_exponent", "decrypted", "valid", "leakage_detected", "inventory_count", "readiness_score"}},
            "verification_failures": [],
        })

    duration = time.perf_counter() - started
    deterministic = [r for r in results if r["policy"] == "deterministic"]
    baseline = [r for r in results if r["policy"] == "baseline"]
    det_summary = _aggregate(results, {"deterministic"})
    base_summary = _aggregate(results, {"baseline"})

    tier_scores: Dict[str, Dict[str, Any]] = {}
    for tier in sorted({str(r["tier"]) for r in deterministic}):
        tier_results = [r for r in deterministic if str(r["tier"]) == tier]
        tier_scores[tier] = {
            "total": len(tier_results),
            "correct": sum(1 for r in tier_results if r["correct"]),
            "score": round(100.0 * sum(1 for r in tier_results if r["correct"]) / len(tier_results), 2) if tier_results else 0.0,
        }

    result = {
        "suite": requested_suite,
        "bundled_suite": suite,
        "version": "0.1.0",
        "tier_filter": tier,
        "limit": limit,
        "started_at": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "duration_seconds": round(duration, 6),
        "total": det_summary["total"],
        "correct": det_summary["correct"],
        "score": det_summary["score"],
        "tier_scores": tier_scores,
        "baseline": base_summary,
        "passed": bool(det_summary["correct"] == det_summary["total"] and det_summary["score"] >= 80.0),
        "tasks": results,
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    result_path = RESULTS_DIR / f"{suite}-{stamp}.json"
    write_json(result_path, result)
    result["result_path"] = str(result_path)
    return result