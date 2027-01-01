"""Deterministic public-key tools for synthetic RSA audit.

These routines are intended for test keys, CTF-style exercises, and authorized
lab environments.  Factoring is bounded so a large production modulus cannot
hang a CLI.
"""

from __future__ import annotations

import math
import random
from typing import Any, Dict, Iterable, List, Optional, Tuple

_SMALL_PRIMES = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
    151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229,
    233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313,
    317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409,
    419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499,
]


def is_prime(n: int, rounds: int = 24) -> bool:
    if n < 2:
        return False
    small = _SMALL_PRIMES
    for p in small:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    # Deterministic bases for 64-bit integers; extra seeded rounds for larger values.
    bases = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    if n >= 1 << 64:
        rng = random.Random(0xC0FFEE)
        bases += [rng.randrange(2, n - 1) for _ in range(max(0, rounds - len(bases)))]
    for a in bases:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_rho(n: int, max_iterations: int) -> Optional[int]:
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    for c in range(1, 129):
        x = y = 2
        d = 1
        iterations = 0
        while d == 1 and iterations < max_iterations:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
            iterations += 1
        if d not in (1, n):
            return d
    return None


def factor_modulus(n: int, max_iterations: int = 20_000) -> Dict[str, Any]:
    """Factor n with trial division plus bounded Pollard rho.

    Returns ``factors`` with multiplicity only when the complete factorization is
    found.  If the iteration budget is exhausted, ``factors`` is empty and
    ``residual`` holds the composite that could not be split.
    """

    if n < 2:
        return {"n": n, "factors": [], "fully_factored": False, "residual": n, "iterations_used": 0, "method": "input-too-small"}
    original = n
    factors: List[int] = []
    iterations = 0
    budget = max(1, int(max_iterations))

    def recurse(value: int) -> None:
        nonlocal iterations
        if value == 1:
            return
        if is_prime(value):
            factors.append(value)
            return
        if iterations >= budget:
            return
        d = _pollard_rho(value, min(budget - iterations, 20_000))
        if d is None or d == value:
            return
        # Count the work conservatively: one budget unit per attempted split is
        # too coarse, so charge the number of rho iterations we actually ran by
        # re-running a tiny probe is unnecessary; instead charge a fixed unit.
        iterations += 1
        recurse(d)
        recurse(value // d)

    # Trial division by small primes (including multi-powers).
    value = n
    for p in _SMALL_PRIMES:
        if value % p == 0:
            while value % p == 0:
                factors.append(p)
                value //= p
    if value > 1:
        recurse(value)

    fully = len(factors) > 0 and math.prod(factors) == original
    found_product = math.prod(factors) if factors else 1
    residual = 1 if fully else original // found_product
    return {
        "n": original,
        "factors": sorted(factors) if fully else [],
        "factorization": sorted(factors) if fully else [],
        "fully_factored": fully,
        "residual": residual,
        "iterations_used": iterations,
        "method": "trial-division+pollard-rho-bounded",
    }


def _continued_fraction(num: int, den: int) -> Iterable[int]:
    while den:
        q = num // den
        yield q
        num, den = den, num - q * den


def _convergents(e: int, n: int) -> Iterable[Tuple[int, int]]:
    h_prev2, h_prev1 = 0, 1
    k_prev2, k_prev1 = 1, 0
    for a in _continued_fraction(e, n):
        h = a * h_prev1 + h_prev2
        k = a * k_prev1 + k_prev2
        yield h, k
        h_prev2, h_prev1 = h_prev1, h
        k_prev2, k_prev1 = k_prev1, k


def wiener_attack(e: int, n: int) -> Dict[str, Any]:
    """Recover d when the private exponent is small (Wiener's attack)."""

    if n <= 0 or e <= 0 or e >= n:
        return {"ok": False, "reason": "invalid RSA public parameters"}
    for k, d in _convergents(e, n):
        if k == 0:
            continue
        if (e * d - 1) % k != 0:
            continue
        phi = (e * d - 1) // k
        if phi <= 0:
            continue
        s = n + 1 - phi
        # p and q are the roots of x^2 - s*x + n = 0.
        disc = s * s - 4 * n
        if disc < 0:
            continue
        root = math.isqrt(disc)
        if root * root != disc or (s - root) % 2 != 0:
            continue
        p = (s - root) // 2
        if p <= 1 or n % p != 0:
            continue
        q = n // p
        if p * q != n or not (is_prime(p) and is_prime(q)):
            continue
        if (e * d) % phi != 1:
            continue
        return {
            "ok": True,
            "d": d,
            "p": p,
            "q": q,
            "phi": phi,
            "convergent": {"k": k, "d": d},
            "method": "wiener_continued_fractions",
        }
    return {"ok": False, "reason": "private exponent not small enough for Wiener's bound", "method": "wiener_continued_fractions"}


def _integer_nth_root(n: int, k: int) -> Tuple[int, bool]:
    if n < 0:
        raise ValueError("negative radicand")
    if n in (0, 1):
        return n, True
    lo, hi = 0, 1
    while hi ** k <= n:
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid ** k <= n:
            lo = mid
        else:
            hi = mid
    root = hi
    return root, root ** k == n


def small_exponent_attack(c: int, e: int) -> Dict[str, Any]:
    """Recover m when c = m^e mod n with no modulus and exact e-th root."""
    if e <= 0 or e > 64 or e > c.bit_length():
        return {"ok": False, "reason": "e is too large for a practical exact e-th root", "exact": False, "method": "integer_e_th_root"}
    root, exact = _integer_nth_root(c, e)
    return {"ok": exact, "m": root if exact else None, "exact": exact, "method": "integer_e_th_root"}


def egcd(a: int, b: int) -> Tuple[int, int, int]:
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    return old_r, old_s, old_t


def common_modulus_attack(c1: int, c2: int, e1: int, e2: int, n: int) -> Dict[str, Any]:
    """Recover m when two encryptions of the same m use coprime exponents."""
    g, s, t = egcd(e1, e2)
    if g != 1:
        return {"ok": False, "reason": "e1 and e2 are not coprime", "method": "common_modulus"}

    def mod_pow_signed(base: int, exponent: int) -> int:
        if exponent >= 0:
            return pow(base, exponent, n)
        return pow(pow(base, -1, n), -exponent, n)

    m = (mod_pow_signed(c1, s) * mod_pow_signed(c2, t)) % n
    verified = pow(m, e1, n) == c1 and pow(m, e2, n) == c2
    return {"ok": verified, "m": m, "verified": verified, "method": "common_modulus_egcd"}


def _phi_from_factors(factors: List[int]) -> int:
    phi = 1
    for p in sorted(set(factors)):
        k = factors.count(p)
        phi *= (p - 1) * (p ** (k - 1))
    return phi


def rsa_audit(
    n: int,
    e: int,
    c: int | None = None,
    c1: int | None = None,
    c2: int | None = None,
    e1: int | None = None,
    e2: int | None = None,
    max_iterations: int = 200_000,
) -> Dict[str, Any]:
    """Run a bounded RSA audit and return all recovered values plus checks."""

    factors_result = factor_modulus(n, max_iterations=max_iterations)
    wiener = wiener_attack(e, n)
    small_e = small_exponent_attack(c, e) if c is not None else {"ok": False, "reason": "no ciphertext"}

    factors = factors_result["factors"] if factors_result["fully_factored"] else []
    phi = _phi_from_factors(factors) if factors else None
    d = None
    if phi is not None and math.gcd(e, phi) == 1:
        d = pow(e, -1, phi)

    # Wiener is useful even when Pollard's budget was exhausted.
    if wiener.get("ok"):
        p, q = wiener["p"], wiener["q"]
        phi = (p - 1) * (q - 1)
        d = wiener["d"]
        factors = [p, q]

    common = None
    if c1 is not None and c2 is not None and e1 is not None and e2 is not None:
        common = common_modulus_attack(c1, c2, e1, e2, n)

    decrypted = None
    decryption_verified = False
    if c is not None and d is not None:
        candidate = pow(c, d, n)
        if pow(candidate, e, n) == c:
            decrypted = candidate
            decryption_verified = True

    if small_e.get("ok") and c is not None:
        # Only accept the root as a decryption if it is consistent with modulus-free data.
        if decrypted is None or small_e["m"] == decrypted:
            decrypted = small_e["m"]
            decryption_verified = True

    if common and common.get("ok"):
        decrypted = common["m"]
        decryption_verified = True

    if common and common.get("ok"):
        attack = "common_modulus"
    elif small_e.get("ok") and c is not None:
        attack = "small_public_exponent"
    elif wiener.get("ok"):
        attack = "wiener"
    elif factors:
        attack = "factor_modulus"
    else:
        attack = "none"

    checks = {
        "factors_product": bool(factors) and math.prod(factors) == n,
        "d_relation": bool(d is not None and phi is not None and (e * d) % phi == 1),
        "decryption_reencryption": decryption_verified,
    }
    # ``verified`` means the audit's internal arithmetic checks passed, not that a
    # break was found.  A key that is not recovered is a valid negative result.
    verified = True
    if factors:
        verified = verified and math.prod(factors) == n
    if d is not None and phi is not None:
        verified = verified and (e * d) % phi == 1
    if decrypted is not None and c is not None:
        verified = verified and pow(decrypted, e, n) == c
    return {
        "n": n,
        "e": e,
        "c": c,
        "factors": factors,
        "factorization": factors,
        "phi": phi,
        "private_exponent": d,
        "decrypted": decrypted,
        "attack": attack,
        "break_found": attack != "none",
        "factor_result": factors_result,
        "wiener": wiener,
        "small_exponent": small_e,
        "common_modulus": common,
        "checks": checks,
        "verified": verified,
        "summary": (
            f"RSA audit: attack={attack}; factors={len(factors)}; "
            f"private_exponent={'recovered' if d is not None else 'not recovered'}; "
            f"decryption={'verified' if decryption_verified else 'not verified'}."
        ),
        "warnings": [
            "Synthetic/test-key audit only; bounded factoring does not prove a production key is weak."
        ] if not factors_result["fully_factored"] else [],
    }