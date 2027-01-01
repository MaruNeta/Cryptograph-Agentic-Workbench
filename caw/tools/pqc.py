"""Static PQC inventory and readiness planning.

The inventory is text/identifier based.  It finds algorithm names in source and
configuration files, classifies them, and produces a deterministic migration
plan.  It cannot prove key sizes, usage, or data flow.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List

# Longest alternatives first so RSA-2048 is not also reported as RSA.
_ALGORITHM_RE = re.compile(
    r"\b(?:"
    r"ML-KEM-[0-9]{1,6}|ML-DSA-[0-9]{1,6}|SLH-DSA-[0-9]{1,6}|"
    r"Kyber(?:[_-]?[A-Za-z0-9]+)?|Dilithium(?:[_-]?[A-Za-z0-9]+)?|"
    r"SPHINCS\+|Falcon(?:[_-]?[A-Za-z0-9]+)?|"
    r"RSA-?[0-9]{1,6}|RSA|ECDSA|ECIES|Ed25519|Ed448|X25519|X448|"
    r"DH|(?<!ML-)(?<!SLH-)DSA|AES-(?:128|192|256)|ChaCha20|RC4|3DES|DES(?:-ECB|-CBC)?|"
    r"Blowfish|MD5|SHA-1|SHA-256|SHA-512"
    r")\b",
    re.IGNORECASE,
)

_CODE_EXTENSIONS = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".rs", ".go", ".c", ".h",
    ".cc", ".cpp", ".hpp", ".java", ".kt", ".cs", ".php", ".rb", ".sh",
    ".yml", ".yaml", ".json", ".toml", ".env", ".conf", ".ini",
}
_SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "dist", "build", "target", "__pycache__"}


def _classify(algorithm: str) -> Dict[str, str]:
    alg = algorithm.upper()
    if alg.startswith(("ML-KEM", "ML-DSA", "SLH-DSA")) or alg.startswith(("KYBER", "DILITHIUM", "SPHINCS", "FALCON")):
        if alg.startswith(("ML-KEM", "KYBER")):
            category = "key-encapsulation"
        else:
            category = "signature"
        return {
            "category": category,
            "pqc_status": "post-quantum",
            "recommendation": algorithm,
            "priority": "low",
        }
    if alg.startswith(("AES-256", "CHACHA20")):
        return {
            "category": "symmetric",
            "pqc_status": "quantum-resistant-symmetric",
            "recommendation": algorithm + " (retain; 256-bit/ChaCha20 is the symmetric baseline)",
            "priority": "low",
        }
    if alg in ("AES-128", "AES-192"):
        return {
            "category": "symmetric",
            "pqc_status": "transitional",
            "recommendation": "AES-256 or ChaCha20-Poly1305 where the protocol allows",
            "priority": "medium",
        }
    if alg.startswith("SHA-256") or alg.startswith("SHA-512"):
        return {
            "category": "hash",
            "pqc_status": "post-quantum",
            "recommendation": algorithm + " (retain)",
            "priority": "low",
        }
    if alg in ("MD5", "SHA-1"):
        return {
            "category": "hash",
            "pqc_status": "legacy",
            "recommendation": "SHA-256/SHA-512",
            "priority": "high",
        }
    if alg in ("RC4", "DES", "3DES", "BLOWFISH"):
        return {
            "category": "symmetric",
            "pqc_status": "legacy",
            "recommendation": "AES-256-GCM or ChaCha20-Poly1305",
            "priority": "high",
        }
    # RSA/ECC/DSA/DH family.
    if alg.startswith(("RSA", "ECDSA", "ECIES", "ED25519", "ED448", "X25519", "X448", "DSA")) or alg == "DH":
        category = "key-encapsulation" if alg in ("X25519", "X448", "DH", "ECIES") else "signature"
        return {
            "category": category,
            "pqc_status": "legacy",
            "recommendation": "ML-KEM-768/1024 (KEM) or ML-DSA-65 (signature), preferably hybrid during transition",
            "priority": "high",
        }
    return {
        "category": "unknown",
        "pqc_status": "unknown",
        "recommendation": "review manually",
        "priority": "medium",
    }


def _candidate_files(path: Path) -> Iterable[Path]:
    if path.is_file():
        yield path
        return
    for root, dirs, files in os.walk(path):
        dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS)
        for name in sorted(files):
            if Path(name).suffix.lower() in _CODE_EXTENSIONS:
                yield Path(root) / name


def inventory_crypto_algorithms(path: str | Path) -> Dict[str, Any]:
    root = Path(path)
    if not root.exists():
        return {"ok": False, "error": f"path not found: {root}", "entries": [], "count": 0}
    entries = []
    seen = set()
    for file_path in _candidate_files(root):
        try:
            lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for lineno, line in enumerate(lines, start=1):
            for match in _ALGORITHM_RE.finditer(line):
                algorithm = match.group(0)
                key = (str(file_path), lineno, algorithm)
                if key in seen:
                    continue
                seen.add(key)
                info = _classify(algorithm)
                entries.append({
                    "file": str(file_path.relative_to(root)) if root.is_dir() else file_path.name,
                    "line": lineno,
                    "algorithm": algorithm,
                    **info,
                    "snippet": line.strip()[:240],
                })
    entries.sort(key=lambda e: (e["file"], e["line"], e["algorithm"]))
    return {"ok": True, "path": str(root), "entries": entries, "count": len(entries)}


def compare_pqc_readiness(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    total = len(entries)
    if total == 0:
        return {"total": 0, "readiness_score": 0.0, "formula": "no entries", "gaps": []}
    by_status: Dict[str, int] = {}
    by_category: Dict[str, int] = {}
    for entry in entries:
        by_status[entry["pqc_status"]] = by_status.get(entry["pqc_status"], 0) + 1
        by_category[entry["category"]] = by_category.get(entry["category"], 0) + 1
    pq = by_status.get("post-quantum", 0) + by_status.get("quantum-resistant-symmetric", 0)
    modern = pq
    legacy = by_status.get("legacy", 0)
    # Transparent weighting: 60% post-quantum primitives, 20% other modern
    # entries, and 20% freedom from legacy algorithms. All terms are fractions.
    pq_fraction = pq / total
    other_fraction = max(0, total - pq - legacy) / total
    legacy_fraction = legacy / total
    score = 100.0 * (0.60 * pq_fraction + 0.20 * other_fraction + 0.20 * (1.0 - legacy_fraction))
    score = max(0.0, min(100.0, score))
    gaps = [
        {"algorithm": e["algorithm"], "file": e["file"], "line": e["line"], "priority": e["priority"], "reason": "legacy algorithm in inventory"}
        for e in entries
        if e["priority"] == "high"
    ]
    return {
        "total": total,
        "readiness_score": round(score, 2),
        "by_status": by_status,
        "by_category": by_category,
        "formula": "100*(0.60*post_quantum + 0.20*other_modern + 0.20*(total-legacy)/total)",
        "gaps": gaps[:200],
        "gap_count": len(gaps),
    }


def plan_pqc_migration(path: str | Path) -> Dict[str, Any]:
    inventory = inventory_crypto_algorithms(path)
    if not inventory.get("ok"):
        return inventory
    readiness = compare_pqc_readiness(inventory["entries"])
    phases = [
        {
            "phase": 1,
            "name": "Inventory and scope",
            "priority": "high",
            "actions": ["Reconcile inventory entries with architecture/data-flow review", "Identify key exchange, signatures, and symmetric boundaries"],
            "exit_criteria": "Every High-priority identifier has an owner and a usage note",
        },
        {
            "phase": 2,
            "name": "Prioritize and design hybrid migration",
            "priority": "high",
            "actions": ["Replace legacy KEM/signature primitives with ML-KEM/ML-DSA or hybrid schemes", "Define crypto-agility and certificate/protocol changes"],
            "exit_criteria": "Migration map covers all High-priority gaps with rollback plans",
        },
        {
            "phase": 3,
            "name": "Pilot in a non-production service",
            "priority": "high",
            "actions": ["Run interop, performance, and failure-mode tests", "Verify hybrid key exchange and signature verification"],
            "exit_criteria": "Pilot passes functional/security tests and performance budget",
        },
        {
            "phase": 4,
            "name": "Deploy in waves",
            "priority": "medium",
            "actions": ["Roll out by service/tenant with monitoring", "Update trust stores, HSMs, and documentation"],
            "exit_criteria": "Targeted services show no increase in error/latency and legacy usage decreases",
        },
        {
            "phase": 5,
            "name": "Verify and monitor",
            "priority": "medium",
            "actions": ["Re-run inventory and PQC readiness", "Audit test vectors and retain migration records"],
            "exit_criteria": "Readiness score improves and residual High-priority gaps have dated plans",
        },
    ]
    return {
        "ok": True,
        "path": str(path),
        "inventory_count": inventory["count"],
        "readiness_score": readiness["readiness_score"],
        "algorithm_counts": readiness["by_category"],
        "status_counts": readiness["by_status"],
        "gap_count": readiness["gap_count"],
        "phases": phases,
        "notes": [
            "Static inventory only; validate actual usage and key sizes before migration.",
            "Hybrid deployment is recommended during the transition period.",
        ],
    }