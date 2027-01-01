"""Orchestrator: goal -> contract -> agent -> independent verification gate."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List

from .agents import get_agent
from .contracts import CONTRACTS, get_contract
from .llm import plan_with_llm, llm_configured
from .report import REPORTS_DIR, write_run
from .types import StateNode, utc_now
from .verification import verify_artifact


DEFAULT_INPUTS: Dict[str, Dict[str, Any] | None] = {
    "analyze-cipher": None,
    "audit-rsa": None,
    "audit-zk": {"demo": "under-constrained"},
    "assess-sidechannel": {"mode": "sidechannel", "key_bits": "101101"},
    "plan-pqc-migration": {"path": "examples/sample-service"},
    "run-benchmark": {"suite": "synthetic"},
    "verify-artifact": None,
}


def _missing_inputs(contract_name: str, inputs: Dict[str, Any]) -> List[str]:
    contract = get_contract(contract_name)
    missing = []
    for field in contract.input_required:
        if field not in inputs or inputs[field] is None or inputs[field] == "":
            missing.append(field)
    return missing


def _state(run_id: str, contract_name: str, agent: str, status: str, attempts: int) -> Dict[str, Any]:
    return {
        "run_id": run_id,
        "contract": contract_name,
        "agent": agent,
        "status": status,
        "attempts": attempts,
        "created_at": utc_now(),
        "nodes": [
            {"id": "plan", "status": "completed", "detail": "contract and agent selected"},
            {"id": "execute", "status": "completed" if status == "released" else "failed", "detail": f"{attempts} attempt(s)", "attempts": attempts},
            {"id": "verify", "status": "passed" if status == "released" else "failed", "detail": "contract coverage + deterministic recomputation"},
            {"id": "release", "status": "completed" if status == "released" else "blocked", "detail": status},
        ],
    }


def run_contract(
    contract_name: str,
    inputs: Dict[str, Any],
    run_id: str | None = None,
    max_revisions: int = 2,
) -> Dict[str, Any]:
    """Run one contract with a revision loop and write a verification report."""

    contract = get_contract(contract_name)
    missing = _missing_inputs(contract_name, inputs)
    if missing:
        raise ValueError(f"missing required inputs for {contract_name}: {missing}")

    agent = get_agent(contract.agent)
    import uuid

    stamp = utc_now().replace(":", "").replace("+00:00", "Z")
    run_id = run_id or f"{contract_name}-{stamp}-{uuid.uuid4().hex[:6]}"

    checks: List[Dict[str, Any]] = []
    last_artifact: Dict[str, Any] | None = None
    last_verification: Dict[str, Any] | None = None
    attempts = 0

    for attempt in range(1, max_revisions + 2):
        attempts = attempt
        context = {"verification": {"checks": checks}} if checks else {}
        try:
            artifact = agent.run(inputs, context)
        except Exception as exc:
            # Do not release an artifact that could not be produced.
            last_artifact = {
                "agent": contract.agent,
                "contract": contract.name,
                "attempt": attempt,
                "inputs": inputs,
                "claims": {},
                "evidence": {},
                "limitations": [f"Agent execution failed: {exc}"],
                "knowledge_packs": [],
            }
            last_verification = {"valid": False, "checks": [], "recomputed": {}, "notes": [str(exc)]}
            break
        last_artifact = artifact
        verification = verify_artifact(artifact)
        last_verification = verification
        if verification["valid"]:
            paths = write_run(run_id, contract, inputs, artifact, verification, "released", attempt)
            return {
                "run_id": run_id,
                "contract": contract.name,
                "agent": artifact["agent"],
                "status": "released",
                "attempts": attempt,
                "artifact": artifact,
                "verification": verification,
                "paths": paths,
            }
        checks = [c for c in verification.get("checks", []) if c.get("status") == "fail"]

    assert last_artifact is not None and last_verification is not None
    paths = write_run(run_id, contract, inputs, last_artifact, last_verification, "failed", attempts)
    return {
        "run_id": run_id,
        "contract": contract.name,
        "agent": last_artifact.get("agent"),
        "status": "failed",
        "attempts": attempts,
        "artifact": last_artifact,
        "verification": last_verification,
        "paths": paths,
    }


def contract_for_goal(goal: str) -> str:
    text = goal.lower()
    if "verify" in text and "artifact" in text:
        return "verify-artifact"
    if "benchmark" in text or "evaluat" in text:
        return "run-benchmark"
    if "pqc" in text or "post-quantum" in text or "post quantum" in text:
        return "plan-pqc-migration"
    if "zk" in text or "zero-knowledge" in text or "circuit" in text:
        return "audit-zk"
    if "padding" in text or "side-channel" in text or "side channel" in text or "sidechannel" in text:
        return "assess-sidechannel"
    if "rsa" in text or "public key" in text or "public-key" in text:
        return "audit-rsa"
    if "cipher" in text or "vigenere" in text or "vigène" in text or "decrypt" in text:
        return "analyze-cipher"
    raise ValueError(f"Could not map goal to a CAW contract: {goal}")


def run_goal(goal: str, inputs: Dict[str, Any] | None = None, **kwargs: Any) -> Dict[str, Any]:
    """Plan and run a goal.

    With an LLM base URL configured, the LLM may propose the contract/inputs;
    deterministic keyword mapping and the verification gate remain the fallback.
    """

    if inputs is None and llm_configured() and os.getenv("CAW_USE_LLM_PLAN", "1") != "0":
        plan = plan_with_llm(goal)
        if plan and plan.get("contract") in CONTRACTS:
            contract_name = plan["contract"]
            inputs = plan.get("inputs") or {}
        else:
            contract_name = contract_for_goal(goal)
            inputs = dict(DEFAULT_INPUTS.get(contract_name) or {})
    else:
        contract_name = contract_for_goal(goal)
        if inputs is None:
            inputs = dict(DEFAULT_INPUTS.get(contract_name) or {})

    inputs = dict(inputs or {})
    return run_contract(contract_name, inputs, **kwargs)