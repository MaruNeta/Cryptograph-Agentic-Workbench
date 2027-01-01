"""CipherAnalyst: classical cipher analysis with deterministic scoring tools."""

from __future__ import annotations

from typing import Any, Dict

from .base import BaseAgent


class CipherAnalyst(BaseAgent):
    name = "CipherAnalyst"
    contract_name = "analyze-cipher"
    subfield = "classical"

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        feedback = [c.get("detail", "") for c in (context or {}).get("verification", {}).get("checks", []) if c.get("status") == "fail"]
        text = str(inputs["text"])
        alphabet = inputs.get("alphabet", "upper")
        max_period = int(inputs.get("max_period", 24))
        if feedback:
            # A failed gate should make the agent widen its search, not repeat it.
            max_period = min(64, max_period + 8)

        crack = self._tool("crack_vigenere", {
            "text": text,
            "alphabet": alphabet,
            "max_period": max_period,
        })
        ic = self._tool("index_of_coincidence", {"text": text, "alphabet": alphabet})
        friedman = self._tool("friedman_estimate", {"text": text, "max_period": 40})
        kasiski = self._tool("kasiski_examination", {"text": text})

        evidence = {
            "crack_vigenere": crack,
            "index_of_coincidence": ic,
            "friedman_estimate": friedman,
            "kasiski_examination": kasiski,
        }

        if inputs.get("key"):
            key = str(inputs["key"])
            from ..tools.classical import vigenere_decrypt
            known_plaintext = vigenere_decrypt(text, key, alphabet)
            evidence["known_key_decrypt"] = {
                "ok": True,
                "key": key,
                "plaintext": known_plaintext,
            }
            plaintext = known_plaintext
            method = "known-key decryption"
            confidence = 1.0
        else:
            plaintext = crack.get("plaintext", "")
            method = crack.get("method", "vigenere analysis")
            confidence = float(crack.get("confidence", 0.0))

        if not crack.get("ok"):
            limitations = ["Text was too short or lacked enough Latin-letter statistics for a reliable key recovery."]
            plaintext = ""
            method = "insufficient data"
            confidence = 0.0
        else:
            limitations = list(crack.get("notes", []))

        summary = (
            f"Recovered a {crack.get('period', '?')}-character Vigenère key with "
            f"chi-squared {float(crack.get('chi2', float('nan'))):.2f}; "
            f"confidence {confidence:.2f}. The plaintext is a hypothesis unless a known plaintext is supplied."
            if crack.get("ok") else
            "No reliable classical recovery was produced; the tool reports insufficient data."
        )

        return self._build(
            inputs,
            {
                "plaintext": plaintext,
                "method": method,
                "confidence": confidence,
                "key": crack.get("key") if not inputs.get("key") else str(inputs["key"]),
                "period": crack.get("period"),
                "summary": summary,
            },
            evidence,
            limitations=limitations,
        )