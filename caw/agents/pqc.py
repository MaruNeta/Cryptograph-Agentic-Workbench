"""PQCMigrator: static inventory, readiness scoring, and phased migration plan."""

from __future__ import annotations

from typing import Any, Dict

from .base import BaseAgent


class PQCMigrator(BaseAgent):
    name = "PQCMigrator"
    contract_name = "plan-pqc-migration"
    subfield = "pqc"

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        path = inputs["path"]
        inventory = self._tool("inventory_crypto_algorithms", {"path": path})
        if not inventory.get("ok"):
            return self._build(
                inputs,
                {
                    "inventory_count": 0,
                    "readiness_score": 0.0,
                    "phases": [],
                    "summary": f"Inventory failed: {inventory.get('error')}",
                },
                {"inventory_crypto_algorithms": inventory},
                limitations=["The supplied path could not be read; no migration plan was produced."],
            )

        readiness = self._tool("compare_pqc_readiness", {"entries": inventory["entries"]})
        plan = self._tool("plan_pqc_migration", {"path": path})
        claims = {
            "inventory_count": int(inventory["count"]),
            "readiness_score": float(readiness["readiness_score"]),
            "phases": plan["phases"],
            "gaps": readiness.get("gaps", []),
            "algorithm_counts": readiness.get("by_category", {}),
            "status_counts": readiness.get("by_status", {}),
            "summary": (
                f"Found {inventory['count']} algorithm identifier(s); "
                f"PQC readiness score {readiness['readiness_score']:.2f}/100; "
                f"{readiness.get('gap_count', 0)} high-priority gap(s)."
            ),
        }
        evidence = {
            "inventory_crypto_algorithms": inventory,
            "compare_pqc_readiness": readiness,
            "plan_pqc_migration": plan,
        }
        limitations = [
            "Static identifier inventory only; it cannot prove key sizes, usage, or data flow.",
            "No claim that the codebase is quantum-safe.",
        ]
        return self._build(inputs, claims, evidence, limitations=limitations)