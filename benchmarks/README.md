# Synthetic benchmark suite

`benchmarks/tasks.json` contains seven deterministic tasks covering all six
agent families (RSA appears in three task variants). Expected values are generated
from the same primitives used by the tools, not from model output.

| Task | Family | Tier | Checks |
| --- | --- | --- | --- |
| `vigenere-caw-01` | classical | 1 | exact plaintext + key |
| `rsa-wiener-01` | rsa | 1 | attack=wiener, d, decrypted |
| `rsa-factor-01` | rsa | 2 | factor list |
| `rsa-common-modulus-01` | common_modulus | 2 | decrypted + attack |
| `zk-underconstrained-01` | zk | 1 | valid=false, wire 3 under-constrained |
| `sidechannel-leakage-01` | sidechannel | 2 | leakage detected + correlation |
| `pqc-inventory-01` | pqc | 2 | inventory count, phases, readiness |

## Running

```bash
caw run-benchmark --suite synthetic
caw run-benchmark --suite cryptanalysisbench --tier 1 --limit 10
caw run-benchmark --suite ctftiny --json
```

`cryptanalysisbench` and `ctftiny` are accepted aliases for the bundled
synthetic suite; this repository does not download public benchmarks. A task is
correct only when the agent's claims pass the task checker **and** the
independent verification gate accepts the artifact.

## Score

- `score = 100 * correct / total` for deterministic tasks.
- `tier_scores` breaks results down by tier.
- `baseline` runs naive no-attack claims through the same checkers (expected 0/7).
- `duration_seconds` is wall-clock for the harness (excluding result-file write).
- `passed` requires 100% deterministic correctness and score >= 80.

Results are written to `benchmarks/results/<suite>-<timestamp>.json`. The dashboard
can load any of these files.

## Adding a task

1. Add an object with `id`, `family`, `tier`, `input`, `expected`, and `check`.
2. Use a deterministic input (fixed seed/vector); no network calls.
3. Pick a check type: `exact_fields`, `factors`, `rsa_wiener`, `decrypted`,
   `zk_invalid`, `sidechannel_true`, or `pqc`.
4. Add/extend an agent so the task is solvable, and add recomputation in the
   verification gate if the claim is factual.
5. Run `pytest -q` and `caw run-benchmark`; update this table.

## Known limitations

- The suite is synthetic and small; it measures plumbing and deterministic tool
  use, not frontier-model cryptanalysis or real-world security.
- Baseline is intentionally naive (no attack), so its 0% is not a strong baseline.
- Public benchmark data/licensing are not bundled.