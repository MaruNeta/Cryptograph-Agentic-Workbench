"""PKCS#1 v1.5 padding helpers and an in-process oracle-mode simulator.

The padding check is a *test harness*: it builds valid/malformed blocks and asks
a supplied oracle implementation how it responds.  It does not attack a remote
service and does not contain a network client.
"""

from __future__ import annotations

import random
from typing import Any, Callable, Dict, List, Tuple


def pkcs1_v15_unpad(block: bytes) -> Tuple[bool, bytes]:
    """Strict PKCS#1 v1.5 padding removal: 00 02 PS(>=8 non-zero) 00 D."""
    if len(block) < 11:
        return False, b""
    if block[0] != 0x00 or block[1] != 0x02:
        return False, b""
    terminator = block.find(b"\x00", 2)
    if terminator == -1 or terminator < 10:
        return False, b""
    return True, block[terminator + 1 :]


def _valid_block(block_size: int, message: bytes, rng: random.Random) -> bytes:
    if len(message) > block_size - 11:
        raise ValueError("message too long for block size")
    ps = bytes(rng.randint(1, 255) for _ in range(block_size - 3 - len(message)))
    return b"\x00\x02" + ps + b"\x00" + message


def _corrupt_blocks(block: bytes) -> Dict[str, bytes]:
    return {
        "bad_type": b"\x00\x01" + block[2:],
        "short": block[:-1],
        "zero_padding": b"\x00\x02" + b"\x00" * (len(block) - 3) + block[-1:],
        "bad_terminator": block[:-1] + b"\x01",
        "flipped_last": block[:-1] + bytes([block[-1] ^ 0xFF]),
    }


def _oracle_factory(mode: str) -> Callable[[bytes], str]:
    if mode == "boolean":
        def oracle(block: bytes) -> str:
            return "valid" if pkcs1_v15_unpad(block)[0] else "invalid"
        return oracle
    if mode == "error_detail":
        def oracle(block: bytes) -> str:
            ok, _ = pkcs1_v15_unpad(block)
            if ok:
                return "valid"
            if len(block) < 11:
                return "error:too_short"
            if block[0] != 0x00 or block[1] != 0x02:
                return "error:bad_header"
            if block.find(b"\x00", 2) < 10:
                return "error:no_terminator"
            return "error:unknown"
        return oracle
    if mode == "strict":
        def oracle(block: bytes) -> str:
            return "valid" if pkcs1_v15_unpad(block)[0] else "invalid"
        return oracle
    raise ValueError(f"unknown oracle mode: {mode}")


def check_padding_oracle(
    mode: str = "error_detail",
    block_size: int = 16,
    message: bytes = b"CAW",
    seed: int = 0,
) -> Dict[str, Any]:
    """Compare responses for a valid block and several malformed blocks.

    ``error_detail`` is the risky mode: distinct error strings can be observed by
    an attacker.  ``boolean`` returns only valid/invalid, so it does not expose a
    distinct error string (though it still reveals one bit of validity).
    """

    rng = random.Random(seed)
    valid = _valid_block(block_size, message, rng)
    oracle = _oracle_factory(mode)
    valid_response = oracle(valid)
    malformed = _corrupt_blocks(valid)
    results = {name: oracle(block) for name, block in malformed.items()}
    distinguishable = {name: resp != valid_response for name, resp in results.items()}
    oracle_leaks = mode == "error_detail" and any(distinguishable.values())

    return {
        "ok": True,
        "mode": mode,
        "block_size": block_size,
        "valid_response": valid_response,
        "malformed_responses": results,
        "distinguishable": distinguishable,
        "oracle_leaks": oracle_leaks,
        "risk": "high" if oracle_leaks else ("medium" if mode == "boolean" else "low"),
        "method": "in_process_pkcs1_v15_oracle_mode_simulation",
        "notes": [
            "Synthetic oracle only; no remote endpoint is contacted.",
            "A boolean oracle still reveals validity bits, so 'low' here means no distinct error string, not 'no side channel'.",
        ],
    }