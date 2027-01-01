"""Deterministic tool layer with an MCP/JSON-RPC compatible interface.

Every tool is a pure function from a JSON-serializable parameter object to a
JSON-serializable result.  Agents call :func:`call_tool`; the MCP transport uses
:func:`run_tool` and :func:`handle_jsonrpc`.
"""

from __future__ import annotations

import json
from typing import Any, Callable, Dict

from . import classical, padding, pqc, rsa, sidechannel, zk


class ToolError(Exception):
    pass


def _classical_text(params: Dict[str, Any]) -> str:
    return params.get("text", "")


def _index_of_coincidence(params: Dict[str, Any]) -> Dict[str, Any]:
    text = _classical_text(params)
    alphabet = params.get("alphabet", "upper")
    value = classical.index_of_coincidence(text, alphabet)
    return {"ok": True, "index_of_coincidence": value, "length": len(classical._letters(text, alphabet))}


def _kasiski(params: Dict[str, Any]) -> Dict[str, Any]:
    return classical.kasiski_examination(
        _classical_text(params),
        ngram=int(params.get("ngram", 3)),
        min_repeat=int(params.get("min_repeat", 2)),
        max_gap=int(params.get("max_gap", 200)),
    )


def _friedman(params: Dict[str, Any]) -> Dict[str, Any]:
    return classical.friedman_estimate(_classical_text(params), params.get("alphabet", "upper"), int(params.get("max_period", 40)))


def _chi_squared(params: Dict[str, Any]) -> Dict[str, Any]:
    text = _classical_text(params)
    alphabet = params.get("alphabet", "upper")
    value = classical.chi_squared(text, alphabet)
    return {"ok": True, "chi_squared": value, "length": len(classical._letters(text, alphabet)), "note": "lower is closer to English"}


def _crack_vigenere(params: Dict[str, Any]) -> Dict[str, Any]:
    return classical.crack_vigenere(
        _classical_text(params),
        alphabet=params.get("alphabet", "upper"),
        min_period=int(params.get("min_period", 1)),
        max_period=int(params.get("max_period", 24)),
        seed=int(params.get("seed", 0)),
        anneal_iterations=int(params.get("anneal_iterations", 1500)),
    )


def _factor_modulus(params: Dict[str, Any]) -> Dict[str, Any]:
    return rsa.factor_modulus(int(params["n"]), max_iterations=int(params.get("max_iterations", 20_000)))


def _wiener(params: Dict[str, Any]) -> Dict[str, Any]:
    return rsa.wiener_attack(int(params["e"]), int(params["n"]))


def _small_exponent(params: Dict[str, Any]) -> Dict[str, Any]:
    return rsa.small_exponent_attack(int(params["c"]), int(params["e"]))


def _common_modulus(params: Dict[str, Any]) -> Dict[str, Any]:
    return rsa.common_modulus_attack(
        int(params["c1"]), int(params["c2"]), int(params["e1"]), int(params["e2"]), int(params["n"])
    )


def _rsa_audit(params: Dict[str, Any]) -> Dict[str, Any]:
    return rsa.rsa_audit(
        int(params["n"]),
        int(params["e"]),
        c=None if params.get("c") is None else int(params["c"]),
        c1=None if params.get("c1") is None else int(params["c1"]),
        c2=None if params.get("c2") is None else int(params["c2"]),
        e1=None if params.get("e1") is None else int(params["e1"]),
        e2=None if params.get("e2") is None else int(params["e2"]),
        max_iterations=int(params.get("max_iterations", 20_000)),
    )


def _verify_zk(params: Dict[str, Any]) -> Dict[str, Any]:
    if "demo" in params:
        circuit = zk.demo_circuit(str(params["demo"]))
        return zk.verify_zk_circuit(
            circuit["witness"],
            circuit["constraints"],
            circuit["public"],
            circuit.get("transcript"),
            circuit.get("challenge"),
        )
    return zk.verify_zk_circuit(
        params["witness"],
        params["constraints"],
        params["public"],
        params.get("transcript"),
        None if params.get("challenge") is None else int(params["challenge"]),
    )


def _sidechannel(params: Dict[str, Any]) -> Dict[str, Any]:
    return sidechannel.run_side_channel_leakage_test(
        params["key_bits"],
        n_traces=int(params.get("n_traces", 1000)),
        noise=float(params.get("noise", 0.3)),
        seed=int(params.get("seed", 0)),
    )


def _padding(params: Dict[str, Any]) -> Dict[str, Any]:
    return padding.check_padding_oracle(
        mode=params.get("mode", "error_detail"),
        block_size=int(params.get("block_size", 16)),
        message=params.get("message", "CAW").encode() if isinstance(params.get("message", "CAW"), str) else params.get("message", b"CAW"),
        seed=int(params.get("seed", 0)),
    )


def _inventory(params: Dict[str, Any]) -> Dict[str, Any]:
    return pqc.inventory_crypto_algorithms(params["path"])


def _pqc_readiness(params: Dict[str, Any]) -> Dict[str, Any]:
    if "entries" in params:
        entries = params["entries"]
    else:
        inv = pqc.inventory_crypto_algorithms(params["path"])
        if not inv.get("ok"):
            return inv
        entries = inv["entries"]
    return pqc.compare_pqc_readiness(entries)


def _pqc_plan(params: Dict[str, Any]) -> Dict[str, Any]:
    return pqc.plan_pqc_migration(params["path"])


_TOOL_FUNCTIONS: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
    "index_of_coincidence": _index_of_coincidence,
    "kasiski_examination": _kasiski,
    "friedman_estimate": _friedman,
    "chi_squared": _chi_squared,
    "crack_vigenere": _crack_vigenere,
    "factor_modulus": _factor_modulus,
    "wiener_attack": _wiener,
    "small_exponent_attack": _small_exponent,
    "common_modulus_attack": _common_modulus,
    "rsa_audit": _rsa_audit,
    "verify_zk_circuit": _verify_zk,
    "run_side_channel_leakage_test": _sidechannel,
    "check_padding_oracle": _padding,
    "inventory_crypto_algorithms": _inventory,
    "compare_pqc_readiness": _pqc_readiness,
    "plan_pqc_migration": _pqc_plan,
}


def _schema(name: str, description: str, properties: Dict[str, Any], required: list[str], output: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "name": name,
        "description": description,
        "input": {"type": "object", "properties": properties, "required": required},
        "output": {"type": "object", "properties": output, "additionalProperties": True},
    }


TOOL_SCHEMAS = {
    name: _schema(
        name,
        description,
        properties,
        required,
        {
            "ok": {"type": "boolean"},
            "detail": {"type": "string"},
            "value": {},
            "result": {},
        },
    )
    for name, (description, properties, required) in {
        "index_of_coincidence": (
            "Compute the normalized index of coincidence of text.",
            {"text": {"type": "string"}, "alphabet": {"type": "string", "enum": ["upper", "lower"], "default": "upper"}},
            ["text"],
        ),
        "kasiski_examination": (
            "Find repeated n-grams and GCD-derived candidate periods.",
            {"text": {"type": "string"}, "ngram": {"type": "integer", "default": 3}, "min_repeat": {"type": "integer", "default": 2}},
            ["text"],
        ),
        "friedman_estimate": (
            "Estimate Vigenère key length with Friedman's IC formula.",
            {"text": {"type": "string"}, "max_period": {"type": "integer", "default": 40}},
            ["text"],
        ),
        "chi_squared": (
            "Score text against English letter frequencies; lower is better.",
            {"text": {"type": "string"}},
            ["text"],
        ),
        "crack_vigenere": (
            "Recover a Vigenère key/plaintext with per-column chi-squared search and seeded annealing.",
            {"text": {"type": "string"}, "max_period": {"type": "integer", "default": 24}},
            ["text"],
        ),
        "factor_modulus": (
            "Factor an integer with trial division and bounded Pollard rho.",
            {"n": {"type": "integer"}, "max_iterations": {"type": "integer", "default": 20000}},
            ["n"],
        ),
        "wiener_attack": (
            "Recover an RSA private exponent when it is small enough for Wiener's attack.",
            {"n": {"type": "integer"}, "e": {"type": "integer"}},
            ["n", "e"],
        ),
        "small_exponent_attack": (
            "Recover a textbook RSA message from an exact e-th root (no modulus).",
            {"c": {"type": "integer"}, "e": {"type": "integer"}},
            ["c", "e"],
        ),
        "common_modulus_attack": (
            "Recover a message encrypted twice under coprime exponents modulo the same n.",
            {"n": {"type": "integer"}, "c1": {"type": "integer"}, "c2": {"type": "integer"}, "e1": {"type": "integer"}, "e2": {"type": "integer"}},
            ["n", "c1", "c2", "e1", "e2"],
        ),
        "rsa_audit": (
            "Bounded RSA audit: factoring, Wiener, small-e, common modulus, and decryption checks.",
            {"n": {"type": "integer"}, "e": {"type": "integer"}, "c": {"type": "integer"}},
            ["n", "e"],
        ),
        "verify_zk_circuit": (
            "Check R1CS-style constraints, under-constrained wires, and a SHA-256 Fiat-Shamir challenge.",
            {"witness": {}, "constraints": {}, "public": {"type": "array", "items": {"type": "integer"}}, "transcript": {"type": "string"}, "challenge": {"type": "integer"}},
            ["witness", "constraints", "public"],
        ),
        "run_side_channel_leakage_test": (
            "Run a synthetic single-bit leakage test and report Pearson correlations/p-values.",
            {"key_bits": {"type": "string"}, "n_traces": {"type": "integer", "default": 1000}, "noise": {"type": "number", "default": 0.3}},
            ["key_bits"],
        ),
        "check_padding_oracle": (
            "Simulate a PKCS#1 v1.5 oracle and report whether malformed blocks get distinct responses.",
            {"mode": {"type": "string", "enum": ["boolean", "error_detail", "strict"], "default": "error_detail"}, "block_size": {"type": "integer", "default": 16}},
            [],
        ),
        "inventory_crypto_algorithms": (
            "Inventory algorithm identifiers in a directory or file.",
            {"path": {"type": "string"}},
            ["path"],
        ),
        "compare_pqc_readiness": (
            "Score PQC readiness from inventory entries or a path.",
            {"path": {"type": "string"}},
            ["path"],
        ),
        "plan_pqc_migration": (
            "Produce a phased PQC migration plan from a static inventory.",
            {"path": {"type": "string"}},
            ["path"],
        ),
        "run_benchmark": (
            "Run the synthetic benchmark suite and record scores/latency.",
            {
                "suite": {"type": "string", "default": "synthetic"},
                "tier": {"type": "string", "enum": ["all", "1", "2"], "default": "all"},
                "limit": {"type": "integer", "default": 100},
            },
            ["suite"],
        ),
        "verify_artifact": (
            "Verify a saved agent artifact against its contract and deterministic evidence.",
            {"artifact_path": {"type": "string"}, "artifact": {"type": "object"}},
            [],
        ),
    }.items()
}

TOOL_NAMES = tuple(TOOL_SCHEMAS)


def call_tool(name: str, params: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Execute a tool and return its raw data (raises :class:`ToolError`)."""

    params = dict(params or {})
    func = _TOOL_FUNCTIONS.get(name)
    if func is None:
        if name in ("run_benchmark", "verify_artifact"):
            # Lazy imports avoid circular dependencies at package load time.
            if name == "run_benchmark":
                from ..benchmark import run_benchmark as _run_benchmark
                return _run_benchmark(**params)
            from ..verification import verify_artifact as _verify_artifact
            return _verify_artifact(**params)
        raise ToolError(f"unknown tool: {name}")
    try:
        result = func(params)
        # A tool may return ok=false for a legitimate negative result (for
        # example, "Wiener did not apply"). Only exceptions are tool errors.
        return result
    except ToolError:
        raise
    except Exception as exc:  # tool boundary: never leak a traceback to an agent
        raise ToolError(f"{name} failed: {exc}") from exc


def run_tool(name: str, params: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """MCP-oriented wrapper: always returns an ok/data/error envelope."""

    try:
        data = call_tool(name, params)
        return {"ok": data.get("ok", True), "data": data}
    except ToolError as exc:
        return {"ok": False, "error": str(exc)}


def handle_jsonrpc(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Handle the subset of MCP JSON-RPC used by CAW's Go server/clients."""

    method = payload.get("method")
    request_id = payload.get("id")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "caw-mcp", "version": "0.1.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": list(TOOL_SCHEMAS.values())}}
    if method == "tools/call":
        params = payload.get("params") or {}
        name = params.get("name")
        if not name:
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32602, "message": "missing tool name"}}
        return {"jsonrpc": "2.0", "id": request_id, "result": run_tool(name, params.get("arguments") or {})}
    if method == "notifications/initialized":
        return {}
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": f"method not found: {method}"}}


def mcp_stdio() -> None:
    """Minimal MCP stdio server: one JSON message per line."""

    for line in __import__("sys").stdin:
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle_jsonrpc(payload)
        if response:
            print(json.dumps(response, separators=(",", ":")), flush=True)