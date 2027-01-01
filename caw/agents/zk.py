"""ZKCircuitAuditor: constraint, under-constrained, and transcript checks."""

from __future__ import annotations

from typing import Any, Dict

from .base import BaseAgent


class ZKCircuitAuditor(BaseAgent):
    name = "ZKCircuitAuditor"
    contract_name = "audit-zk"
    subfield = "zk"

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        demo = inputs.get("demo")
        if demo:
            result = self._tool("verify_zk_circuit", {"demo": demo})
            circuit_label = f"demo:{demo}"
        else:
            params = {
                "witness": inputs["witness"],
                "constraints": inputs["constraints"],
                "public": inputs.get("public", []),
                "transcript": inputs.get("transcript"),
                "challenge": inputs.get("challenge"),
            }
            result = self._tool("verify_zk_circuit", params)
            circuit_label = "user-circuit"

        claims = {
            "valid": bool(result.get("valid")),
            "under_constrained": list(result.get("under_constrained") or []),
            "errors": list(result.get("errors") or []),
            "challenge_ok": result.get("challenge_ok"),
            "summary": (
                f"{circuit_label}: valid={result.get('valid')}, "
                f"under_constrained={result.get('under_constrained')}, "
                f"errors={len(result.get('errors') or [])}, "
                f"challenge_ok={result.get('challenge_ok')}."
            ),
        }
        evidence = {"verify_zk_circuit": result}
        limitations = [
            "Toy R1CS-style arithmetic circuit check over a prime field; not a full zk-SNARK/STARK audit.",
            "No trusted-setup, protocol, or real-circuit complexity claims are made.",
        ]
        return self._build(inputs, claims, evidence, limitations=limitations)