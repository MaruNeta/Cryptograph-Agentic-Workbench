# Verification Report — run-benchmark-2027-01-01T170652.783Z-93c3fc

**Status:** failed  
**Contract:** `run-benchmark`  
**Agent:** `Evaluator`  
**Attempts:** 3  
**Generated:** 2027-01-01T17:06:59.296Z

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
| duration_seconds | 2.138568 |
| passed | true |
| tier_scores | {"1": {"total": 3, "correct": 3, "score": 100.0}, "2": {"total": 4, "correct": 4, "score": 100.0}} |
| summary | Benchmark synthetic: 100.00 over 7 tasks in 2.139s. |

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
| provenance:known_tools | fail | unknown evidence tools: ['run_benchmark'] |
| recompute:score | pass | score mismatch |
| recompute:total | pass | total mismatch |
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
caw verify-artifact reports/run-benchmark-2027-01-01T170652.783Z-93c3fc/artifact.json
```
