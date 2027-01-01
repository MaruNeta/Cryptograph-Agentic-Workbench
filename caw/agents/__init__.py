"""Agent registry."""

from __future__ import annotations

from typing import Dict

from .base import BaseAgent
from .cipher import CipherAnalyst
from .evaluator import Evaluator
from .implementation import ImplementationAuditor
from .pqc import PQCMigrator
from .public_key import PublicKeyAuditor
from .verifier import VerifierAgent
from .zk import ZKCircuitAuditor

AGENTS: Dict[str, BaseAgent] = {
    "CipherAnalyst": CipherAnalyst(),
    "PublicKeyAuditor": PublicKeyAuditor(),
    "ImplementationAuditor": ImplementationAuditor(),
    "ZKCircuitAuditor": ZKCircuitAuditor(),
    "PQCMigrator": PQCMigrator(),
    "Evaluator": Evaluator(),
    "Verifier": VerifierAgent(),
}


def get_agent(name: str) -> BaseAgent:
    try:
        return AGENTS[name]
    except KeyError as exc:
        raise KeyError(f"Unknown agent: {name}") from exc


__all__ = ["AGENTS", "BaseAgent", "CipherAnalyst", "PublicKeyAuditor", "ImplementationAuditor", "ZKCircuitAuditor", "PQCMigrator", "Evaluator", "get_agent"]