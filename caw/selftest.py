"""Self-tests used by `caw verify --all` and the pytest suite."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from .benchmark import run_benchmark
from .tools.classical import vigenere_encrypt
from .tools.registry import TOOL_SCHEMAS, call_tool
from .verification import verify_artifact

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_SERVICE = REPO_ROOT / "examples" / "sample-service"


def _check(name: str, func) -> Dict[str, str]:
    try:
        detail = func()
        return {"name": name, "status": "pass", "detail": str(detail)}
    except Exception as exc:
        return {"name": name, "status": "fail", "detail": f"{type(exc).__name__}: {exc}"}


def run_self_test() -> List[Dict[str, str]]:
    checks: List[Dict[str, str]] = []

    def tool_count() -> str:
        return f"{len(TOOL_SCHEMAS)} tools registered (minimum 10)"

    def pack_count() -> str:
        from .knowledge_loader import load_knowledge_packs

        return f"{len(load_knowledge_packs())} knowledge packs (minimum 5)"

    def rsa_factor() -> str:
        result = call_tool("factor_modulus", {"n": 3233})
        assert result["factors"] == [53, 61], result
        return "3233 = 53 * 61"

    def rsa_decrypt() -> str:
        result = call_tool("rsa_audit", {"n": 3233, "e": 17, "c": 2790})
        assert result["verified"] is True
        assert result["decrypted"] == 65, result
        return "2790^2753 mod 3233 = 65 (re-encryption verified)"

    def zk_valid() -> str:
        result = call_tool("verify_zk_circuit", {"demo": "valid"})
        assert result["valid"] is True, result
        return "valid demo circuit accepted"

    def zk_underconstrained() -> str:
        result = call_tool("verify_zk_circuit", {"demo": "under-constrained"})
        assert result["valid"] is False
        assert 3 in result["under_constrained"], result
        return "under-constrained wire 3 reported"

    def pqc_inventory() -> str:
        result = call_tool("inventory_crypto_algorithms", {"path": str(SAMPLE_SERVICE)})
        assert result["ok"] and result["count"] >= 10, result
        return f"{result['count']} algorithm identifiers found in sample service"

    def tamper_detected() -> str:
        tasks = json.loads((REPO_ROOT / "benchmarks" / "tasks.json").read_text(encoding="utf-8"))
        ciphertext = next(t["input"]["text"] for t in tasks["tasks"] if t["family"] == "classical")
        crack = call_tool("crack_vigenere", {"text": ciphertext, "max_period": 12})
        valid_artifact = {
            "agent": "CipherAnalyst",
            "contract": "analyze-cipher",
            "claims": {
                "plaintext": crack["plaintext"],
                "method": crack["method"],
                "confidence": crack["confidence"],
                "key": crack["key"],
                "period": crack["period"],
                "summary": "self-test artifact",
            },
            "evidence": {"crack_vigenere": crack},
        }
        assert verify_artifact(valid_artifact)["valid"] is True
        tampered = json.loads(json.dumps(valid_artifact))
        tampered["claims"]["plaintext"] = "TAMPERED"
        report = verify_artifact(tampered)
        assert report["valid"] is False
        return "valid artifact accepted; tampered plaintext rejected"

    def benchmark() -> str:
        result = run_benchmark()
        assert result["score"] == 100.0 and result["correct"] == result["total"], result
        return f"{result['correct']}/{result['total']} tasks, {result['score']:.2f}, {result['duration_seconds']:.3f}s"

    checks.append(_check("tool registry", tool_count))
    checks.append(_check("knowledge packs", pack_count))
    checks.append(_check("RSA factor 3233", rsa_factor))
    checks.append(_check("RSA decrypt/re-encrypt", rsa_decrypt))
    checks.append(_check("ZK valid demo", zk_valid))
    checks.append(_check("ZK under-constrained demo", zk_underconstrained))
    checks.append(_check("PQC sample inventory", pqc_inventory))
    checks.append(_check("verification gate rejects tampering", tamper_detected))
    checks.append(_check("synthetic benchmark", benchmark))
    return checks