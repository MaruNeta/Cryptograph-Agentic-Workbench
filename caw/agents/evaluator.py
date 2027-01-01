"""Evaluator: runs the deterministic synthetic benchmark and reports measured results."""

from __future__ import annotations

from typing import Any, Dict

from .base import BaseAgent


class Evaluator(BaseAgent):
    name = "Evaluator"
    contract_name = "run-benchmark"
    subfield = None

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        params = {
            "suite": inputs.get("suite", "synthetic"),
            "tier": inputs.get("tier", "all"),
            "limit": int(inputs.get("limit", 100)),
        }
        result = self._tool("run_benchmark", params)
        claims = {
            "score": float(result.get("score", 0.0)),
            "total": int(result.get("total", 0)),
            "duration_seconds": float(result.get("duration_seconds", 0.0)),
            "passed": bool(result.get("passed", False)),
            "tier_scores": result.get("tier_scores", {}),
            "summary": (
                f"Benchmark {result.get('suite', 'synthetic')}: {result.get('score', 0.0):.2f} "
                f"over {result.get('total', 0)} tasks in {result.get('duration_seconds', 0.0):.3f}s."
            ),
        }
        evidence = {"run_benchmark": result}
        limitations = [
            "Synthetic tasks only; results do not generalize to public benchmarks or real agents.",
            "The default policy is deterministic; optional LLM planning is not required for reproducibility.",
        ]
        return self._build(inputs, claims, evidence, limitations=limitations)