import json
import subprocess
import sys
from pathlib import Path

from caw.verification import verify_artifact

ROOT = Path(__file__).resolve().parents[1]


def _run(*args):
    return subprocess.run(
        [sys.executable, "-m", "caw", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_rsa_audit_is_released_and_verified():
    proc = _run("audit-rsa", "--n", "3233", "--e", "17", "--c", "2790", "--json")
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)
    assert result["status"] == "released"
    assert result["verification_valid"] is True
    assert result["claims"]["private_exponent"] == 2753
    assert result["claims"]["decrypted"] == 65


def test_cli_zk_under_constrained_is_released_as_negative_result():
    proc = _run("audit-zk", "--demo", "under-constrained", "--json")
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)
    assert result["verification_valid"] is True
    assert result["claims"]["valid"] is False
    assert result["claims"]["under_constrained"] == [3]


def test_cli_pqc_inventory_and_plan():
    proc = _run("plan-pqc-migration", "--path", "examples/sample-service", "--json")
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)
    assert result["verification_valid"] is True
    assert result["claims"]["inventory_count"] == 11
    assert len(result["claims"]["phases"]) == 5
    assert result["claims"]["readiness_score"] > 0


def test_tampered_artifact_is_rejected():
    tasks = json.loads((ROOT / "benchmarks" / "tasks.json").read_text())
    entries = tasks["tasks"] if isinstance(tasks, dict) else tasks
    ciphertext = next(t for t in entries if t["id"] == "vigenere-caw-01")["input"]["text"]
    proc = _run("analyze-cipher", "--text", ciphertext, "--max-period", "12", "--json")
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)
    assert result["verification_valid"] is True

    artifact = json.loads(Path(result["artifact_path"]).read_text())
    artifact["claims"]["key"] = "WRONG"
    tampered = Path(result["artifact_path"]).with_name("tampered.json")
    tampered.write_text(json.dumps(artifact))
    try:
        verdict = verify_artifact(tampered)
        assert verdict["valid"] is False
    finally:
        tampered.unlink(missing_ok=True)