# Verification Report — assess-sidechannel-2027-01-01T170630.666Z-2098e9

**Status:** released  
**Contract:** `assess-sidechannel`  
**Agent:** `ImplementationAuditor`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:06:30.674Z

## Inputs

| Input | Value |
| --- | --- |
| mode | "padding" |
| oracle_mode | "error_detail" |
| block_size | 16 |
| message | "CAW" |
| seed | 0 |

## Claims

| Claim | Value |
| --- | --- |
| leakage_detected | false |
| padding_oracle_leaks | true |
| risk | high |
| summary | Padding-oracle mode simulation (error_detail): oracle_leaks=True, risk=high. This is an in-process harness, not a remote attack. |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| check_padding_oracle | {"ok": true, "oracle_leaks": true} |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.leakage_detected | pass | present with type bool |
| coverage:claims.summary | pass | present with type str |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:padding_oracle_leaks | pass | padding oracle mismatch |
| scope:no_overclaim | pass | summary is within scope |

## Recomputed values

```json
{
  "recompute:padding_oracle_leaks": true
}
```

## Limitations

- Synthetic oracle only; no remote endpoint or production implementation is contacted.
- A boolean oracle still reveals validity bits; the risk label is about distinct error strings.

## Release rule

An artifact is released only when every check passes and all factual claims match deterministic tool evidence. If this report says NOT RELEASED, treat the result as a failed verification or a negative result, not as a validated attack.

## Reproduction

```bash
caw verify-artifact reports/assess-sidechannel-2027-01-01T170630.666Z-2098e9/artifact.json
```
