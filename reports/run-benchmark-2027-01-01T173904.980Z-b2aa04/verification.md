# Verification Report — run-benchmark-2027-01-01T173904.980Z-b2aa04

**Status:** released  
**Contract:** `run-benchmark`  
**Agent:** `Evaluator`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:39:06.293Z

## Inputs

| Input | Value |
| --- | --- |
| suite | "synthetic" |
| tier | "all" |
| limit | 100 |

## Claims

| Claim | Value |
| --- | --- |
| score | 100.0 |
| total | 7 |
| duration_seconds | 1.304762 |
| passed | true |
| tier_scores | {"1": {"total": 3, "correct": 3, "score": 100.0}, "2": {"total": 4, "correct": 4, "score": 100.0}} |
| summary | Benchmark synthetic: 100.00 over 7 tasks in 1.305s. |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| run_benchmark | {"total": 7, "score": 100.0} |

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
caw verify-artifact reports/run-benchmark-2027-01-01T173904.980Z-b2aa04/artifact.json
```
