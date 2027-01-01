"""Shared data shapes for contracts, artifacts, and verification."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def utc_now() -> str:
    """Return an ISO-8601 UTC timestamp with milliseconds."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


@dataclass
class Contract:
    """A task contract: what goes in, what comes out, and what is out of scope."""

    name: str
    agent: str
    description: str
    input_required: List[str]
    output_required: Dict[str, type]
    success_criteria: List[str]
    scope_limits: List[str]
    tools: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "agent": self.agent,
            "description": self.description,
            "input_required": list(self.input_required),
            "output_required": {k: getattr(v, "__name__", str(v)) for k, v in self.output_required.items()},
            "success_criteria": list(self.success_criteria),
            "scope_limits": list(self.scope_limits),
            "tools": list(self.tools),
        }


@dataclass
class ToolResult:
    """Wrapper returned by tool calls when a caller needs status metadata."""

    name: str
    ok: bool
    data: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "ok": self.ok, "data": self.data, "error": self.error}


@dataclass
class VerificationCheck:
    name: str
    status: str  # pass | fail | skip
    detail: str


@dataclass
class VerificationReport:
    valid: bool
    checks: List[VerificationCheck]
    recomputed: Dict[str, Any] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "valid": self.valid,
            "checks": [c.__dict__ for c in self.checks],
            "recomputed": self.recomputed,
            "notes": self.notes,
        }


@dataclass
class StateNode:
    id: str
    status: str  # pending | completed | failed | skipped
    detail: str = ""
    attempts: int = 0


def make_artifact(
    agent: str,
    contract: str,
    inputs: Dict[str, Any],
    claims: Dict[str, Any],
    evidence: Dict[str, Any],
    attempt: int = 1,
    limitations: Optional[List[str]] = None,
    knowledge_packs: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Create a consistently shaped agent artifact.

    ``claims`` contains conclusions (some produced by the model, some copied from
    deterministic tools).  ``evidence`` maps tool names to their raw outputs and is
    the only acceptable provenance for factual claims.
    """

    return {
        "agent": agent,
        "contract": contract,
        "attempt": attempt,
        "inputs": inputs,
        "claims": claims,
        "evidence": evidence,
        "limitations": list(limitations or []),
        "knowledge_packs": list(knowledge_packs or []),
        "created_at": utc_now(),
    }