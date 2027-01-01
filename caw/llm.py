"""Optional OpenAI-compatible planner/client.

CAW runs deterministically by default so results are reproducible.  If
CAW_LLM_BASE_URL is set and CAW_USE_LLM_PLAN is not "0", run_goal() may ask an
LLM for a contract/input plan and then fall back to deterministic execution on
any parse or transport error.  All cryptographic calculations still happen in
tools; the LLM only proposes the plan.
"""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Dict, List


def llm_configured() -> bool:
    return bool(os.getenv("CAW_LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL"))


def chat_completion(
    messages: List[Dict[str, str]],
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    timeout: int = 30,
) -> str:
    base = (base_url or os.getenv("CAW_LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL") or "").rstrip("/")
    if not base:
        raise RuntimeError("LLM base URL is not configured")
    model = model or os.getenv("CAW_LLM_MODEL") or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
    api_key = api_key or os.getenv("CAW_LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or "ollama"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }
    request = urllib.request.Request(
        base + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    return body["choices"][0]["message"]["content"]


def plan_with_llm(goal: str) -> Dict[str, Any] | None:
    """Ask a model for a contract/input plan. Returns None on any failure."""

    prompt = (
        "You are planning a CAW cryptographic analysis task. Return one JSON object "
        "with exactly these keys: \"contract\" (one of analyze-cipher, audit-rsa, "
        "audit-zk, assess-sidechannel, plan-pqc-migration, run-benchmark, "
        "verify-artifact) and \"inputs\" (a JSON object with the contract's required "
        "inputs). Do not perform cryptography in the plan. Goal: " + goal
    )
    try:
        raw = chat_completion([
            {"role": "system", "content": "You output only JSON. Never invent tool results."},
            {"role": "user", "content": prompt},
        ])
        data = json.loads(raw)
        contract = data.get("contract")
        inputs = data.get("inputs")
        if contract in {
            "analyze-cipher", "audit-rsa", "audit-zk", "assess-sidechannel",
            "plan-pqc-migration", "run-benchmark", "verify-artifact",
        } and isinstance(inputs, dict):
            return {"contract": contract, "inputs": inputs}
    except Exception:
        return None
    return None