# Verification Report — run-benchmark-2027-01-01T174138.173Z-1ea5fd

**Status:** released  
**Contract:** `run-benchmark`  
**Agent:** `Evaluator`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:41:39.435Z

## Inputs

| Input | Value |
| --- | --- |
| suite | "cryptanalysisbench" |
| tier | "1" |
| limit | 10 |

## Claims

| Claim | Value |
| --- | --- |
| score | 100.0 |
| total | 3 |
| duration_seconds | 1.25226 |
| passed | true |
| tier_scores | {"1": {"total": 3, "correct": 3, "score": 100.0}} |
| summary | Benchmark cryptanalysisbench: 100.00 over 3 tasks in 1.252s. |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| run_benchmark | {"total": 3, "score": 100.0} |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.score | pass | present with type float |
| coverage:claims.total | pass | present with type int |
| coverage:claims.duration_seconds | pass | present with type float |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:score | pass | score matches benchmark result |
| recompute:total | pass | total matches benchmark result |
| scope:no_overclaim | pass | summary is within scope |

## Recomputed values

```json
{
  "recompute:score": true,
  "recompute:total": true
}
```

## Limitations

- Synthetic tasks only; results do not generalize to public benchmarks or real agents.
- The default policy is deterministic; optional LLM planning is not required for reproducibility.

## Release rule

An artifact is released only when every check passes and all factual claims match deterministic tool evidence. If this report says NOT RELEASED, treat the result as a failed verification or a negative result, not as a validated attack.

## Reproduction

```bash
caw verify-artifact reports/run-benchmark-2027-01-01T174138.173Z-1ea5fd/artifact.json
```
