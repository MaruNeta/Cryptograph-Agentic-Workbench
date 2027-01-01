"""Verifier: independent artifact verification as an agent/tool boundary."""

from __future__ import annotations

from typing import Any, Dict

from .base import BaseAgent


class VerifierAgent(BaseAgent):
    name = "Verifier"
    contract_name = "verify-artifact"
    subfield = None

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        artifact_path = inputs.get("artifact_path") or inputs.get("path")
        if not artifact_path:
            raise ValueError("artifact_path is required")
        result = self._tool("verify_artifact", {"artifact_path": str(artifact_path)})
        claims = {
            "valid": bool(result.get("valid")),
            "summary": result.get("summary", ""),
            "checks": result.get("checks", []),
            "recomputed": result.get("recomputed", {}),
        }
        evidence = {"verify_artifact": result}
        limitations = [
            "Verification checks CAW contracts and deterministic tool evidence; it is not a formal proof system.",
        ]
        return self._build(inputs, claims, evidence, limitations=limitations)