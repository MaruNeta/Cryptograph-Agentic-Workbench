"""Agent base class and adaptive knowledge-pack loading."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..types import make_artifact
from ..tools.registry import call_tool

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"


def load_knowledge_packs(subfield: str | None = None) -> List[Dict[str, Any]]:
    packs = []
    for path in sorted(KNOWLEDGE_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if subfield and data.get("subfield") != subfield:
            continue
        packs.append(data)
    return packs


def pack_ids(subfield: str | None = None) -> List[str]:
    return [p["id"] for p in load_knowledge_packs(subfield)]


class BaseAgent:
    name = "BaseAgent"
    contract_name = ""
    subfield: str | None = None

    def run(self, inputs: Dict[str, Any], context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        raise NotImplementedError

    def _build(
        self,
        inputs: Dict[str, Any],
        claims: Dict[str, Any],
        evidence: Dict[str, Any],
        limitations: Optional[List[str]] = None,
        attempt: int = 1,
    ) -> Dict[str, Any]:
        return make_artifact(
            agent=self.name,
            contract=self.contract_name,
            inputs=inputs,
            claims=claims,
            evidence=evidence,
            attempt=attempt,
            limitations=limitations,
            knowledge_packs=pack_ids(self.subfield),
        )

    def _tool(self, name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        result = call_tool(name, params)
        if not isinstance(result, dict):
            raise RuntimeError(f"tool {name} returned non-object data")
        return result