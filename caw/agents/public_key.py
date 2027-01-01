"""PublicKeyAuditor: bounded RSA audit with deterministic tool composition."""

from __future__ import annotations

from typing import Any, Dict

from .base import BaseAgent


class PublicKeyAuditor(BaseAgent):
    name = "PublicKeyAuditor"
    contract_name = "audit-rsa"
    subfield = "public_key"

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        feedback = [c.get("detail", "") for c in (context or {}).get("verification", {}).get("checks", []) if c.get("status") == "fail"]
        n = int(inputs["n"])
        e = int(inputs["e"])
        c = None if inputs.get("c") is None else int(inputs["c"])
        max_iterations = int(inputs.get("max_iterations", 20_000))
        if feedback:
            max_iterations = min(500_000, max_iterations * 4)

        audit = self._tool("rsa_audit", {
            "n": n,
            "e": e,
            "c": c,
            "c1": inputs.get("c1"),
            "c2": inputs.get("c2"),
            "e1": inputs.get("e1"),
            "e2": inputs.get("e2"),
            "max_iterations": max_iterations,
        })
        factors = self._tool("factor_modulus", {"n": n, "max_iterations": max_iterations})
        wiener = self._tool("wiener_attack", {"n": n, "e": e})
        small_e = self._tool("small_exponent_attack", {"c": c, "e": e}) if c is not None else {"ok": False, "reason": "no ciphertext"}
        evidence = {
            "rsa_audit": audit,
            "factor_modulus": factors,
            "wiener_attack": wiener,
            "small_exponent_attack": small_e,
        }
        if c is not None and inputs.get("c1") is not None and inputs.get("c2") is not None:
            evidence["common_modulus_attack"] = self._tool("common_modulus_attack", {
                "n": n,
                "c1": int(inputs["c1"]),
                "c2": int(inputs["c2"]),
                "e1": int(inputs["e1"]),
                "e2": int(inputs["e2"]),
            })

        claims = {
            "factors": audit.get("factors", []),
            "phi": audit.get("phi"),
            "private_exponent": audit.get("private_exponent"),
            "decrypted": audit.get("decrypted"),
            "attack": audit.get("attack", "none"),
            "break_found": bool(audit.get("break_found")),
            "verified": bool(audit.get("verified")),
            "summary": audit.get("summary", "RSA audit completed."),
        }
        limitations = [
            "Synthetic/test-key RSA only; bounded factoring does not prove a production key is weak.",
            "A 'none' attack means the bounded tools did not recover a key, not that the key is secure.",
        ]
        if not audit.get("factor_result", {}).get("fully_factored"):
            limitations.append("Factoring hit its iteration budget; private exponent recovery may still be possible via another attack.")
        return self._build(inputs, claims, evidence, limitations=limitations)