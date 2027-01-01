# Verification Report — audit-zk-2027-01-01T174047.331Z-2e85b3

**Status:** released  
**Contract:** `audit-zk`  
**Agent:** `ZKCircuitAuditor`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:40:47.336Z

## Inputs

| Input | Value |
| --- | --- |
| demo | "under-constrained" |

## Claims

| Claim | Value |
| --- | --- |
| valid | false |
| under_constrained | [3] |
| errors | [] |
| challenge_ok | null |
| summary | demo:under-constrained: valid=False, under_constrained=[3], errors=0, challenge_ok=None. |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| verify_zk_circuit | {"valid": false, "under_constrained": [3]} |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.valid | pass | present with type bool |
| coverage:claims.summary | pass | present with type str |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:valid | pass | validity mismatch |
| recompute:under_constrained | pass | under-constrained list mismatch |
| recompute:challenge_ok | pass | challenge result mismatch |
| scope:no_overclaim | pass | summary is within scope |

## Recomputed values

```json
{
  "recompute:valid": true,
  "recompute:under_constrained": true,
  "recompute:challenge_ok": true
}
```

## Limitations

- Toy R1CS-style arithmetic circuit check over a prime field; not a full zk-SNARK/STARK audit.
- No trusted-setup, protocol, or real-circuit complexity claims are made.

## Release rule

An artifact is released only when every check passes and all factual claims match deterministic tool evidence. If this report says NOT RELEASED, treat the result as a failed verification or a negative result, not as a validated attack.

## Reproduction

```bash
caw verify-artifact reports/audit-zk-2027-01-01T174047.331Z-2e85b3/artifact.json
```
