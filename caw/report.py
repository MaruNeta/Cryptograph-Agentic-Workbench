"""Automatic verification reports and run artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from .common import ensure_dir, preview, write_json
from .types import Contract, utc_now

REPO_ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = REPO_ROOT / "reports"


def _md_table(rows: list[tuple[str, str]], header_key: str = "Field", header_value: str = "Value") -> str:
    lines = [f"| {header_key} | {header_value} |", "| --- | --- |"]
    for key, value in rows:
        text = str(value).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {key} | {text[:1200]} |")
    return "\n".join(lines)


def _verification_markdown(
    run_id: str,
    contract: Contract,
    inputs: Dict[str, Any],
    artifact: Dict[str, Any],
    verification: Dict[str, Any],
    status: str,
    attempts: int,
) -> str:
    claims = artifact.get("claims") or {}
    evidence = artifact.get("evidence") or {}
    checks = verification.get("checks") or []
    lines = [
        f"# Verification Report — {run_id}",
        "",
        f"**Status:** {status}  ",
        f"**Contract:** `{contract.name}`  ",
        f"**Agent:** `{artifact.get('agent', contract.agent)}`  ",
        f"**Attempts:** {attempts}  ",
        f"**Generated:** {utc_now()}",
        "",
        "## Inputs",
        "",
        _md_table([(str(k), preview(json.dumps(v, default=str), 500)) for k, v in inputs.items()], "Input", "Value"),
        "",
        "## Claims",
        "",
        _md_table([(str(k), preview(json.dumps(v, default=str) if not isinstance(v, str) else v, 800)) for k, v in claims.items()], "Claim", "Value"),
        "",
        "## Evidence (deterministic tool outputs)",
        "",
    ]
    if evidence:
        ev_rows = []
        for tool, data in evidence.items():
            if isinstance(data, dict):
                summary = {k: v for k, v in data.items() if k in {
                    "ok", "valid", "attack", "factors", "private_exponent", "decrypted",
                    "plaintext", "key", "period", "leakage_detected", "oracle_leaks",
                    "inventory_count", "readiness_score", "score", "total", "under_constrained",
                }}
                ev_rows.append((tool, preview(json.dumps(summary, default=str), 600) if summary else preview(json.dumps(data, default=str), 300)))
            else:
                ev_rows.append((tool, preview(data, 300)))
        lines.append(_md_table(ev_rows, "Tool", "Result summary"))
    else:
        lines.append("_No evidence._")

    lines.extend([
        "",
        "## Verification checks",
        "",
        "| Check | Status | Detail |",
        "| --- | --- | --- |",
    ])
    for check in checks:
        detail = str(check.get("detail", "")).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {check.get('name', '')} | {check.get('status', '')} | {detail[:800]} |")
    if not checks:
        lines.append("| _none_ | skip | _no checks_ |")

    lines.extend([
        "",
        "## Recomputed values",
        "",
        "```json",
        json.dumps(verification.get("recomputed", {}), indent=2, default=str)[:4000],
        "```",
        "",
        "## Limitations",
        "",
    ])
    limitations = artifact.get("limitations") or []
    lines.extend(f"- {item}" for item in limitations) if limitations else lines.append("- None recorded.")
    lines.extend([
        "",
        "## Release rule",
        "",
        "An artifact is released only when every check passes and all factual claims match "
        "deterministic tool evidence. If this report says NOT RELEASED, treat the result as "
        "a failed verification or a negative result, not as a validated attack.",
        "",
        "## Reproduction",
        "",
        f"```bash",
        f"caw verify-artifact reports/{run_id}/artifact.json",
        f"```",
        "",
    ])
    return "\n".join(lines)


def write_run(
    run_id: str,
    contract: Contract,
    inputs: Dict[str, Any],
    artifact: Dict[str, Any],
    verification: Dict[str, Any],
    status: str,
    attempts: int,
) -> Dict[str, str]:
    run_dir = ensure_dir(REPORTS_DIR / run_id)
    artifact_path = run_dir / "artifact.json"
    state_path = run_dir / "state.json"
    report_path = run_dir / "verification.md"

    write_json(artifact_path, artifact)
    state = {
        "run_id": run_id,
        "contract": contract.name,
        "agent": artifact.get("agent"),
        "status": status,
        "attempts": attempts,
        "created_at": utc_now(),
        "nodes": [
            {"id": "plan", "status": "completed", "detail": "contract and agent selected"},
            {"id": "execute", "status": "completed" if status == "released" else "failed", "detail": f"{attempts} attempt(s)", "attempts": attempts},
            {"id": "verify", "status": "passed" if verification.get("valid") else "failed", "detail": "contract coverage + deterministic recomputation"},
            {"id": "release", "status": "completed" if status == "released" else "blocked", "detail": status},
        ],
    }
    write_json(state_path, state)
    report_path.write_text(
        _verification_markdown(run_id, contract, inputs, artifact, verification, status, attempts),
        encoding="utf-8",
    )
    return {
        "run_dir": str(run_dir),
        "artifact_path": str(artifact_path),
        "state_path": str(state_path),
        "report_path": str(report_path),
    }