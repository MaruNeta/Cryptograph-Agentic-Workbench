import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_synthetic_benchmark_seven_of_seven():
    proc = subprocess.run(
        [sys.executable, "-m", "caw", "run-benchmark", "--suite", "synthetic", "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)
    assert result["status"] == "released"
    assert result["verification_valid"] is True
    claims = result["claims"]
    assert claims["total"] == 7
    assert claims["score"] == 100.0
    assert claims["passed"] is True
    assert claims["tier_scores"]["1"]["correct"] == 3
    assert claims["tier_scores"]["2"]["correct"] == 4