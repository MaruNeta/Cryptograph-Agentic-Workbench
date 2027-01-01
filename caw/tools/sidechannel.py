"""Synthetic side-channel leakage detection and padding-oracle mode checks.

The leakage test uses a transparent single-bit Hamming-weight model: each trace
sample is the XOR of one key bit and one plaintext bit plus Gaussian noise.  It
is a deterministic test of the detection math, not a measurement of real hardware.
"""

from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Sequence


def _bits(value: str | Sequence[int]) -> List[int]:
    if isinstance(value, str):
        text = value.strip()
        if text.lower().startswith("0b"):
            text = text[2:]
        if all(ch in "01" for ch in text):
            return [int(ch) for ch in text]
        # Fall back to decimal bits.
        n = int(text, 0)
        return [(n >> (7 - i)) & 1 for i in range(8)]
    return [int(b) & 1 for b in value]


def _pearson(x: Sequence[float], y: Sequence[float]) -> tuple[float, float]:
    n = len(x)
    if n < 3 or len(y) != n:
        return 0.0, 1.0
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    sxx = sum((xi - mx) ** 2 for xi in x)
    syy = sum((yi - my) ** 2 for yi in y)
    denom = math.sqrt(sxx * syy)
    if denom == 0:
        return 0.0, 1.0
    r = sxy / denom
    r = max(-1.0, min(1.0, r))
    if abs(r) >= 1.0:
        return r, 0.0
    t = r * math.sqrt((n - 2) / (1 - r * r))
    # Normal survival function; accurate enough for the large samples used here.
    p = math.erfc(abs(t) / math.sqrt(2))
    return r, min(1.0, max(0.0, p))


def run_side_channel_leakage_test(
    key_bits: str | Sequence[int],
    n_traces: int = 1000,
    noise: float = 0.3,
    seed: int = 0,
) -> Dict[str, Any]:
    key = _bits(key_bits)
    if len(key) < 2:
        return {"ok": False, "error": "need at least two key bits", "leakage_detected": False}
    n_traces = max(20, int(n_traces))
    noise = max(0.0, float(noise))
    rng = random.Random(seed)

    data = [[rng.randint(0, 1) for _ in key] for _ in range(n_traces)]
    traces: List[List[float]] = []
    for t in range(n_traces):
        traces.append([
            (key[j] ^ data[t][j]) + rng.gauss(0.0, noise)
            for j in range(len(key))
        ])

    bits = []
    for j, kbit in enumerate(key):
        hypothesis = [data[t][j] ^ kbit for t in range(n_traces)]
        column = [traces[t][j] for t in range(n_traces)]
        r, p = _pearson(hypothesis, column)
        bits.append({
            "bit": j,
            "key_bit": kbit,
            "correlation": r,
            "p_value": p,
            "leakage": bool(abs(r) > 0.5 and p < 0.01),
        })

    # Control: use a shifted key hypothesis; a correct detector should not fire.
    control_bits = key[1:] + key[:1]
    control = []
    for j, kbit in enumerate(control_bits):
        hypothesis = [data[t][j] ^ kbit for t in range(n_traces)]
        column = [traces[t][j] for t in range(n_traces)]
        r, p = _pearson(hypothesis, column)
        control.append({"bit": j, "correlation": r, "p_value": p})

    detected = [b for b in bits if b["leakage"]]
    return {
        "ok": True,
        "method": "synthetic_single_bit_hamming_weight_pearson",
        "leakage_detected": bool(detected),
        "max_correlation": max(abs(b["correlation"]) for b in bits),
        "min_p_value": min(b["p_value"] for b in bits),
        "leakage_bits": [b["bit"] for b in detected],
        "bits": bits,
        "control_max_correlation": max(abs(c["correlation"]) for c in control),
        "n_traces": n_traces,
        "noise": noise,
        "key_bit_count": len(key),
        "notes": [
            "Synthetic model only: sample_j = (key_bit_j XOR data_bit_j) + noise.",
            "A positive result means the detector found a correlation in this model; it is not hardware evidence.",
        ],
    }