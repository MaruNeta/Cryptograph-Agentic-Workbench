"""ImplementationAuditor: synthetic padding-oracle and side-channel assessments."""

from __future__ import annotations

from typing import Any, Dict

from .base import BaseAgent


class ImplementationAuditor(BaseAgent):
    name = "ImplementationAuditor"
    contract_name = "assess-sidechannel"
    subfield = "side_channel"

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        mode = str(inputs.get("mode", "sidechannel")).lower()
        feedback = [c.get("detail", "") for c in (context or {}).get("verification", {}).get("checks", []) if c.get("status") == "fail"]
        if feedback:
            mode = "sidechannel"  # re-run the measurable synthetic test after a gate failure

        if mode in {"padding", "padding-oracle", "padding_oracle"}:
            result = self._tool("check_padding_oracle", {
                "mode": inputs.get("oracle_mode", "error_detail"),
                "block_size": int(inputs.get("block_size", 16)),
                "message": inputs.get("message", "CAW"),
                "seed": int(inputs.get("seed", 0)),
            })
            evidence = {"check_padding_oracle": result}
            claims = {
                "leakage_detected": False,
                "padding_oracle_leaks": bool(result.get("oracle_leaks")),
                "risk": result.get("risk", "low"),
                "summary": (
                    f"Padding-oracle mode simulation ({result.get('mode')}): "
                    f"oracle_leaks={result.get('oracle_leaks')}, risk={result.get('risk')}. "
                    "This is an in-process harness, not a remote attack."
                ),
            }
            limitations = [
                "Synthetic oracle only; no remote endpoint or production implementation is contacted.",
                "A boolean oracle still reveals validity bits; the risk label is about distinct error strings.",
            ]
            return self._build(inputs, claims, evidence, limitations=limitations)

        # Default: synthetic leakage detection.
        key_bits = inputs.get("key_bits", "101010")
        result = self._tool("run_side_channel_leakage_test", {
            "key_bits": key_bits,
            "n_traces": int(inputs.get("n_traces", 1000)),
            "noise": float(inputs.get("noise", 0.3)),
            "seed": int(inputs.get("seed", 0)),
        })
        evidence = {"run_side_channel_leakage_test": result}
        claims = {
            "leakage_detected": bool(result.get("leakage_detected")),
            "max_correlation": result.get("max_correlation"),
            "min_p_value": result.get("min_p_value"),
            "leakage_bits": result.get("leakage_bits", []),
            "summary": (
                f"Synthetic leakage test: detected={result.get('leakage_detected')}, "
                f"max|r|={result.get('max_correlation'):.3f}, min p={result.get('min_p_value'):.2g}."
                if result.get("ok") else
                "Leakage test did not run: " + str(result.get("error", "unknown error"))
            ),
        }
        limitations = list(result.get("notes", []))
        limitations.append("Synthetic single-bit model only; not hardware or production evidence.")
        return self._build(inputs, claims, evidence, limitations=limitations)