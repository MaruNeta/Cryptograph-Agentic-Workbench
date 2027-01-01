"""Minimal R1CS-style circuit and Fiat-Shamir transcript checks.

This is a teaching/audit harness, not a SNARK verifier.  It checks arithmetic
constraints over a prime field, flags witness/public signals that no constraint
uses, and recomputes a SHA-256-based challenge when a transcript is supplied.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Optional, Sequence, Union

# 2^127 - 1 is a Mersenne prime and keeps examples fast while exercising big ints.
FIELD_PRIME = (1 << 127) - 1


def _witness_list(witness: Union[Dict[int, int], Dict[str, int], Sequence[int]]) -> List[int]:
    if isinstance(witness, dict):
        def key(item: tuple[str, int]) -> tuple[int, str]:
            k, _ = item
            return (0, str(int(k))) if str(k).lstrip("-").isdigit() else (1, str(k))
        return [int(v) for _, v in sorted(witness.items(), key=key)]
    return [int(v) for v in witness]


def _constraints_list(constraints: Sequence[Any]) -> List[Tuple[int, int, int]]:
    out = []
    for index, con in enumerate(constraints):
        if isinstance(con, dict):
            a, b, c = con["a"], con["b"], con["c"]
        else:
            if len(con) != 3:
                raise ValueError(f"constraint {index} must have 3 wires")
            a, b, c = con
        out.append((int(a), int(b), int(c)))
    return out


def demo_circuit(name: str) -> Dict[str, Any]:
    """Return built-in toy circuits for CLI/benchmark use."""

    if name == "valid":
        return {
            "witness": [3, 5, 15],
            "constraints": [[0, 1, 2]],
            "public": [2],
            "transcript": "caw-demo-valid",
            "challenge": None,
        }
    if name == "under-constrained":
        # The extra witness wire 3 is never constrained and is not public.
        return {
            "witness": [3, 5, 15, 7],
            "constraints": [[0, 1, 2]],
            "public": [2],
            "transcript": "caw-demo-underconstrained",
            "challenge": None,
        }
    if name == "bad-constraint":
        return {
            "witness": [3, 5, 14],
            "constraints": [[0, 1, 2]],
            "public": [2],
            "transcript": "caw-demo-bad",
            "challenge": None,
        }
    if name == "bad-challenge":
        return {
            "witness": [3, 5, 15],
            "constraints": [[0, 1, 2]],
            "public": [2],
            "transcript": "caw-demo-valid",
            "challenge": 12345,
        }
    raise ValueError(f"unknown demo circuit: {name}")


def verify_zk_circuit(
    witness: Union[Dict[int, int], Dict[str, int], Sequence[int]],
    constraints: Sequence[Any],
    public: Sequence[int],
    transcript: str | None = None,
    challenge: int | None = None,
) -> Dict[str, Any]:
    wires = _witness_list(witness)
    parsed = _constraints_list(constraints)
    public_ids = [int(x) for x in public]

    errors: List[str] = []
    for a, b, c in parsed:
        if min(a, b, c) < 0 or max(a, b, c) >= len(wires):
            errors.append(f"constraint wire out of range: {(a, b, c)}")
    if errors:
        return {
            "valid": False,
            "errors": errors,
            "under_constrained": [],
            "challenge_ok": None,
            "field_prime": FIELD_PRIME,
            "num_constraints": len(parsed),
            "witness_length": len(wires),
        }

    for a, b, c in parsed:
        if (wires[a] * wires[b]) % FIELD_PRIME != wires[c] % FIELD_PRIME:
            errors.append(f"constraint failed: ({a} * {b}) mod p != {c}")

    used = {i for con in parsed for i in con}
    unused_witness = [i for i in range(len(wires)) if i not in used]
    unbound_public = [i for i in public_ids if i not in used]
    under_constrained = sorted(set(unused_witness + unbound_public))

    challenge_ok: Optional[bool] = None
    if transcript is not None and challenge is not None:
        payload = transcript.encode("utf-8") + json.dumps(public_ids, sort_keys=True).encode("utf-8")
        expected = int.from_bytes(hashlib.sha256(payload).digest(), "big") % FIELD_PRIME
        challenge_ok = (int(challenge) % FIELD_PRIME) == expected
        if not challenge_ok:
            errors.append("Fiat-Shamir challenge does not match transcript/public signals")

    return {
        "valid": not errors and not under_constrained and challenge_ok is not False,
        "errors": errors,
        "under_constrained": under_constrained,
        "challenge_ok": challenge_ok,
        "field_prime": FIELD_PRIME,
        "num_constraints": len(parsed),
        "witness_length": len(wires),
        "method": "r1cs_constraint_check_plus_sha256_fiat_shamir",
    }