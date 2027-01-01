"""Deterministic classical-cipher tools.

The model may choose a hypothesis; these functions compute the statistics and
the recovered key.  All functions are pure except for explicitly seeded random
refinement, so runs are reproducible.
"""

from __future__ import annotations

import math
import random
from collections import Counter
from typing import Any, Dict, Iterable, List, Sequence, Tuple

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# English letter frequencies in percent (standard cryptographic reference table).
ENGLISH_FREQS = {
    "A": 8.17, "B": 1.49, "C": 2.78, "D": 4.25, "E": 12.70, "F": 2.23,
    "G": 2.02, "H": 6.09, "I": 6.97, "J": 0.15, "K": 0.77, "L": 4.03,
    "M": 2.41, "N": 6.75, "O": 7.51, "P": 1.93, "Q": 0.10, "R": 5.99,
    "S": 6.33, "T": 9.06, "U": 2.76, "V": 0.98, "W": 2.36, "X": 0.15,
    "Y": 1.97, "Z": 0.07,
}


def _letters(text: str, alphabet: str = "upper") -> str:
    if alphabet == "lower":
        return "".join(ch for ch in text.lower() if ch.isalpha())
    return "".join(ch for ch in text.upper() if ch in ALPHABET)


def vigenere_encrypt(text: str, key: str, alphabet: str = "upper") -> str:
    key = key.upper()
    if not key:
        raise ValueError("key must contain at least one letter")
    out: List[str] = []
    ki = 0
    for ch in text:
        if ch.isalpha() and ch.upper() in ALPHABET:
            base = ord("A") if alphabet == "upper" else ord("a")
            shift = ord(key[ki % len(key)]) - ord("A")
            value = (ord(ch.upper()) - ord("A") + shift) % 26
            out.append(chr(value + base))
            ki += 1
        else:
            out.append(ch)
    return "".join(out)


def vigenere_decrypt(text: str, key: str, alphabet: str = "upper") -> str:
    key = key.upper()
    if not key:
        raise ValueError("key must contain at least one letter")
    out: List[str] = []
    ki = 0
    for ch in text:
        if ch.isalpha() and ch.upper() in ALPHABET:
            base = ord("A") if alphabet == "upper" else ord("a")
            shift = ord(key[ki % len(key)]) - ord("A")
            value = (ord(ch.upper()) - ord("A") - shift) % 26
            out.append(chr(value + base))
            ki += 1
        else:
            out.append(ch)
    return "".join(out)


def index_of_coincidence(text: str, alphabet: str = "upper") -> float:
    """Index of coincidence (IC), normalized to the 0..1 range used by Friedman."""
    letters = _letters(text, alphabet)
    n = len(letters)
    if n < 2:
        return 0.0
    counts = Counter(letters)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def chi_squared(text: str, alphabet: str = "upper") -> float:
    """Chi-squared distance from English letter frequencies; lower is better."""
    letters = _letters(text, alphabet)
    n = len(letters)
    if n == 0:
        return float("inf")
    counts = Counter(letters)
    total = 0.0
    for ch, expected_pct in ENGLISH_FREQS.items():
        expected = n * expected_pct / 100.0
        observed = counts.get(ch, 0)
        total += (observed - expected) ** 2 / expected
    return total


def _score_letters(letters: str, key: str) -> float:
    if not key:
        return float("inf")
    decrypted = vigenere_decrypt(letters, key, "upper")
    return chi_squared(decrypted, "upper")


def _best_column_letter(column: str) -> str:
    best = "A"
    best_score = float("inf")
    for candidate in ALPHABET:
        score = _score_letters(column, candidate)
        if score < best_score:
            best_score = score
            best = candidate
    return best


def kasiski_examination(text: str, ngram: int = 3, min_repeat: int = 2, max_gap: int = 200) -> Dict[str, Any]:
    """Find repeated n-grams and the GCD of their spacings."""
    letters = _letters(text, "upper")
    positions: Dict[str, List[int]] = {}
    for i in range(len(letters) - ngram + 1):
        gram = letters[i : i + ngram]
        positions.setdefault(gram, []).append(i)

    repeated = []
    gap_lists: Dict[int, List[int]] = {}
    for gram, pos in positions.items():
        if len(pos) < min_repeat:
            continue
        gaps = [b - a for a, b in zip(pos, pos[1:]) if b - a <= max_gap]
        if not gaps:
            continue
        g = gaps[0]
        for x in gaps[1:]:
            g = math.gcd(g, x)
        if g > 1:
            gap_lists.setdefault(g, []).extend(gaps)
        repeated.append({"ngram": gram, "positions": pos[:20], "gaps": gaps[:20], "gcd": g})

    periods = []
    for period, gaps in sorted(gap_lists.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:10]:
        periods.append({"period": period, "gap_observations": len(gaps), "gcd": math.gcd(*gaps) if gaps else period})

    return {
        "ngram_size": ngram,
        "repeated_ngrams": repeated[:20],
        "periods": periods,
        "note": "Kasiski suggests candidate periods; confirm with IC/chi-squared.",
    }


def friedman_estimate(text: str, alphabet: str = "upper", max_period: int = 40) -> Dict[str, Any]:
    """Friedman's IC-based key-length estimate."""
    letters = _letters(text, alphabet)
    n = len(letters)
    ic = index_of_coincidence(letters, alphabet)
    if n < 10 or ic <= 0:
        return {"estimate": None, "ic": ic, "length": n, "candidates": []}
    # Friedman formula: k = 0.027 n / ((n-1) IC - 0.038 n - 0.0015)
    denominator = (n - 1) * ic - 0.038 * n - 0.0015
    estimate = 0.027 * n / denominator if denominator != 0 else None
    candidates = []
    if estimate is not None and math.isfinite(estimate) and estimate > 0:
        for period in range(1, min(max_period, n) + 1):
            candidates.append({"period": period, "distance": abs(period - estimate)})
        candidates.sort(key=lambda c: c["distance"])
        candidates = candidates[:5]
    return {"estimate": estimate, "ic": ic, "length": n, "candidates": candidates}


def crack_vigenere(
    text: str,
    alphabet: str = "upper",
    min_period: int = 1,
    max_period: int = 24,
    seed: int = 0,
    anneal_iterations: int = 1500,
) -> Dict[str, Any]:
    """Recover a Vigenère key with per-column chi-squared search + annealing.

    Per-column exhaustive search is the workhorse; simulated annealing is a
    deterministic refinement with a fixed seed.  Both are used only on the Latin
    alphabet, matching CAW's stated scope.
    """

    letters = _letters(text, alphabet)
    if len(letters) < 8:
        return {
            "ok": False,
            "error": "text too short for reliable classical analysis",
            "length": len(letters),
            "method": "none",
        }

    best: Dict[str, Any] | None = None
    period_results = []
    # Require enough letters per candidate period to avoid overfitting short
    # columns; this also keeps short CLI inputs from reporting spurious keys.
    effective_max = min(max_period, max(1, len(letters) // 16))
    start = max(1, min_period)
    if start > effective_max:
        effective_max = start
    for period in range(start, effective_max + 1):
        key_chars = [_best_column_letter(letters[i::period]) for i in range(period)]
        key = "".join(key_chars)
        decrypted = vigenere_decrypt(letters, key, "upper")
        score = chi_squared(decrypted, "upper")
        objective = score + 0.75 * period
        ic = index_of_coincidence(decrypted, "upper")
        period_results.append({"period": period, "key": key, "chi2": score, "objective": objective, "ic": ic})
        if best is None or objective < best["objective"]:
            best = {"period": period, "key": key, "chi2": score, "objective": objective, "ic": ic}

    if best is None:
        return {"ok": False, "error": "no candidate period", "length": len(letters)}

    # Deterministic simulated annealing over the best key.
    rng = random.Random(seed)
    key = list(best["key"])
    current = best["chi2"]
    best_key = "".join(key)
    best_score = current
    temperature = 4.0
    for _ in range(max(0, int(anneal_iterations))):
        idx = rng.randrange(len(key))
        old = key[idx]
        new = ALPHABET[rng.randrange(26)]
        if new == old:
            continue
        key[idx] = new
        new_score = _score_letters(letters, "".join(key))
        delta = new_score - current
        if delta <= 0 or rng.random() < math.exp(-delta / max(temperature, 1e-9)):
            current = new_score
            if current < best_score:
                best_score = current
                best_key = "".join(key)
        else:
            key[idx] = old
        temperature = max(0.15, temperature * 0.999)

    plaintext_letters = vigenere_decrypt(letters, best_key, "upper")
    # Reinsert non-letters into the original text for a human-readable result.
    out: List[str] = []
    li = 0
    for ch in text:
        if ch.isalpha() and ch.upper() in ALPHABET:
            out.append(plaintext_letters[li])
            li += 1
        else:
            out.append(ch)
    plaintext = "".join(out)

    period_results.sort(key=lambda item: item["objective"])
    confidence = 0.55
    if len(letters) >= 200:
        confidence += 0.15
    if len(letters) >= 800:
        confidence += 0.10
    # Lower normalized chi-squared means a stronger English fit.
    normalized = best_score / max(1, len(letters))
    if normalized < 0.05:
        confidence += 0.10
    confidence = round(min(0.97, max(0.5, confidence)), 2)

    return {
        "ok": True,
        "method": "vigenere_column_chi2_simulated_annealing",
        "key": best_key,
        "period": len(best_key),
        "plaintext": plaintext,
        "plaintext_letters": plaintext_letters,
        "chi2": best_score,
        "ic": index_of_coincidence(plaintext_letters, "upper"),
        "length": len(letters),
        "confidence": confidence,
        "candidates": period_results[:5],
        "notes": [
            "Key/period are model hypotheses scored by English chi-squared; verify with a known plaintext when available.",
            "Short texts and non-English languages are out of scope.",
        ],
    }


def analyze_classical(text: str, alphabet: str = "upper", max_period: int = 24) -> Dict[str, Any]:
    """Run the classical toolkit and return a compact analysis bundle."""
    letters = _letters(text, alphabet)
    return {
        "index_of_coincidence": index_of_coincidence(letters, alphabet),
        "friedman": friedman_estimate(letters, alphabet),
        "kasiski": kasiski_examination(letters),
        "crack": crack_vigenere(letters, alphabet, max_period=max_period),
        "length": len(letters),
    }