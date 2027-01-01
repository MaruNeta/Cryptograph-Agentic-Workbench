"""Command-line interface for CAW."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict

from . import __version__
from .benchmark import run_benchmark
from .orchestrator import run_contract
from .tools.registry import TOOL_SCHEMAS, TOOL_NAMES
from .knowledge_loader import load_knowledge_packs  # type: ignore


def _print_json(payload: Dict[str, Any]) -> None:
    print(json.dumps(payload, indent=2, default=str))


def _summary(result: Dict[str, Any]) -> Dict[str, Any]:
    artifact = result.get("artifact") or {}
    verification = result.get("verification") or {}
    checks = verification.get("checks") or []
    return {
        "run_id": result.get("run_id"),
        "contract": result.get("contract"),
        "agent": result.get("agent"),
        "status": result.get("status"),
        "attempts": result.get("attempts"),
        "claims": (artifact.get("claims") or {}),
        "verification_valid": bool(verification.get("valid")),
        "verification_failures": [c.get("detail") for c in checks if c.get("status") == "fail"][:10],
        "report_path": (result.get("paths") or {}).get("report_path"),
        "artifact_path": (result.get("paths") or {}).get("artifact_path"),
    }


def _print_human(result: Dict[str, Any]) -> None:
    summary = _summary(result)
    print(f"[{summary['status'].upper()}] {summary['contract']} via {summary['agent']} (attempts: {summary['attempts']})")
    print("Claims:")
    print(json.dumps(summary["claims"], indent=2, default=str))
    print(f"Verification valid: {summary['verification_valid']}")
    if summary["verification_failures"]:
        print("Failures:")
        for item in summary["verification_failures"]:
            print(f"  - {item}")
    print(f"Report: {summary['report_path']}")
    print(f"Artifact: {summary['artifact_path']}")


def _cmd_analyze(args: argparse.Namespace) -> int:
    result = run_contract("analyze-cipher", {
        "text": args.text,
        "alphabet": args.alphabet,
        "max_period": args.max_period,
    })
    if args.json:
        _print_json(_summary(result))
    else:
        _print_human(result)
    return 0 if result["status"] == "released" else 1


def _cmd_audit_rsa(args: argparse.Namespace) -> int:
    inputs: Dict[str, object] = {"n": args.n, "e": args.e, "max_iterations": args.max_iterations}
    for key in ("c", "c1", "c2", "e1", "e2"):
        value = getattr(args, key)
        if value is not None:
            inputs[key] = value
    result = run_contract("audit-rsa", inputs)
    if args.json:
        _print_json(_summary(result))
    else:
        _print_human(result)
    return 0 if result["status"] == "released" else 1


def _cmd_audit_zk(args: argparse.Namespace) -> int:
    if args.demo:
        inputs: Dict[str, object] = {"demo": args.demo}
    else:
        try:
            witness = json.loads(args.witness)
            constraints = json.loads(args.constraints)
            public = json.loads(args.public) if args.public else []
        except Exception as exc:
            print(f"error: invalid JSON circuit input: {exc}", file=sys.stderr)
            return 2
        inputs = {
            "witness": witness,
            "constraints": constraints,
            "public": public,
            "transcript": args.transcript,
            "challenge": args.challenge,
        }
    result = run_contract("audit-zk", inputs)
    if args.json:
        _print_json(_summary(result))
    else:
        _print_human(result)
    return 0 if result["status"] == "released" else 1


def _cmd_sidechannel(args: argparse.Namespace) -> int:
    inputs: Dict[str, object] = {"mode": args.mode}
    if args.mode == "padding":
        inputs.update({
            "oracle_mode": args.oracle_mode,
            "block_size": args.block_size,
            "message": args.message,
            "seed": args.seed,
        })
    else:
        inputs.update({
            "key_bits": args.key_bits,
            "n_traces": args.traces,
            "noise": args.noise,
            "seed": args.seed,
        })
    result = run_contract("assess-sidechannel", inputs)
    if args.json:
        _print_json(_summary(result))
    else:
        _print_human(result)
    return 0 if result["status"] == "released" else 1


def _cmd_pqc(args: argparse.Namespace) -> int:
    result = run_contract("plan-pqc-migration", {"path": args.path})
    if args.json:
        _print_json(_summary(result))
    else:
        _print_human(result)
    return 0 if result["status"] == "released" else 1


def _cmd_benchmark(args: argparse.Namespace) -> int:
    result = run_contract("run-benchmark", {
        "suite": args.suite,
        "tier": args.tier,
        "limit": args.limit,
    })
    if args.json:
        _print_json(_summary(result))
    else:
        _print_human(result)
        claims = result["artifact"].get("claims") or {}
        print(f"Benchmark score: {claims.get('score')}/{100} over {claims.get('total')} tasks")
    return 0 if result["status"] == "released" else 1


def _cmd_verify_artifact(args: argparse.Namespace) -> int:
    result = run_contract("verify-artifact", {"artifact_path": args.artifact_path})
    if args.json:
        _print_json(_summary(result))
    else:
        _print_human(result)
        claims = result["artifact"].get("claims") or {}
        print(f"Original artifact valid: {claims.get('valid')}")
    return 0 if result["status"] == "released" else 1


def _cmd_tools(args: argparse.Namespace) -> int:
    if args.json:
        _print_json({"tools": list(TOOL_SCHEMAS.values()), "count": len(TOOL_NAMES)})
    else:
        print(f"{len(TOOL_NAMES)} deterministic tools:")
        for name in TOOL_NAMES:
            print(f"  {name}")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    from .selftest import run_self_test

    checks = run_self_test()
    print(f"caw self-test: {sum(1 for c in checks if c['status'] == 'pass')}/{len(checks)} passed")
    for check in checks:
        print(f"  [{check['status'].upper()}] {check['name']}: {check['detail']}")
    return 0 if all(c["status"] == "pass" for c in checks) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="caw",
        description="Cryptographic Agent Workbench: agents decide, deterministic tools compute and verify.",
    )
    parser.add_argument("--version", action="version", version=f"caw {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("analyze-cipher", help="Analyze a classical cipher text.")
    p.add_argument("--text", required=True)
    p.add_argument("--alphabet", choices=["upper", "lower"], default="upper")
    p.add_argument("--max-period", type=int, default=24)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_analyze)

    p = sub.add_parser("audit-rsa", help="Audit a synthetic RSA key/ciphertext.")
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--e", type=int, required=True)
    p.add_argument("--c", type=int)
    p.add_argument("--c1", type=int)
    p.add_argument("--c2", type=int)
    p.add_argument("--e1", type=int)
    p.add_argument("--e2", type=int)
    p.add_argument("--max-iterations", type=int, default=20000)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_audit_rsa)

    p = sub.add_parser("audit-zk", help="Check a toy circuit/witness or built-in demo.")
    p.add_argument("--demo", choices=["valid", "under-constrained", "bad-constraint", "bad-challenge"])
    p.add_argument("--witness", help="JSON array or object for witness wires")
    p.add_argument("--constraints", help="JSON array of [a,b,c] constraints")
    p.add_argument("--public", default="[]", help="JSON array of public wire indices")
    p.add_argument("--transcript")
    p.add_argument("--challenge", type=int)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_audit_zk)

    p = sub.add_parser("assess-sidechannel", help="Run a synthetic leakage test or padding-oracle mode check.")
    p.add_argument("--mode", choices=["sidechannel", "padding"], default="sidechannel")
    p.add_argument("--key-bits", default="101101")
    p.add_argument("--traces", type=int, default=1000)
    p.add_argument("--noise", type=float, default=0.3)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--oracle-mode", choices=["boolean", "error_detail", "strict"], default="error_detail")
    p.add_argument("--block-size", type=int, default=16)
    p.add_argument("--message", default="CAW")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_sidechannel)

    p = sub.add_parser("plan-pqc-migration", help="Inventory algorithms and plan PQC migration.")
    p.add_argument("--path", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_pqc)

    p = sub.add_parser("run-benchmark", help="Run the synthetic benchmark suite.")
    p.add_argument("--suite", default="synthetic", choices=["synthetic", "cryptanalysisbench", "ctftiny"])
    p.add_argument("--tier", default="all", choices=["all", "1", "2"])
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_benchmark)

    p = sub.add_parser("verify-artifact", help="Verify a saved agent artifact JSON.")
    p.add_argument("artifact_path")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_verify_artifact)

    p = sub.add_parser("tools", help="List deterministic tools.")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_tools)

    p = sub.add_parser("verify", help="Run CAW self-tests (including the benchmark).")
    p.add_argument("--all", action="store_true", help="Run all self-tests")
    p.set_defaults(func=_cmd_verify)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "verify" and not args.all:
        print("usage: caw verify --all", file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())