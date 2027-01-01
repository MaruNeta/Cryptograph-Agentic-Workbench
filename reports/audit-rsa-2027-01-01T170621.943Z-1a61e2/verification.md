# Verification Report — audit-rsa-2027-01-01T170621.943Z-1a61e2

**Status:** released  
**Contract:** `audit-rsa`  
**Agent:** `PublicKeyAuditor`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:06:21.951Z

## Inputs

| Input | Value |
| --- | --- |
| n | 3233 |
| e | 17 |
| max_iterations | 20000 |
| c | 2790 |

## Claims

| Claim | Value |
| --- | --- |
| factors | [53, 61] |
| phi | 3120 |
| private_exponent | 2753 |
| decrypted | 65 |
| attack | factor_modulus |
| break_found | true |
| verified | true |
| summary | RSA audit: attack=factor_modulus; factors=2; private_exponent=recovered; decryption=verified. |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| rsa_audit | {"factors": [53, 61], "private_exponent": 2753, "decrypted": 65, "attack": "factor_modulus"} |
| factor_modulus | {"factors": [53, 61]} |
| wiener_attack | {"ok": false} |
| small_exponent_attack | {"ok": false} |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.attack | pass | present with type str |
| coverage:claims.summary | pass | present with type str |
| coverage:claims.verified | pass | present with type bool |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:factors | pass | claim=[53, 61] tool=[53, 61] |
| recompute:private_exponent | pass | claim=2753 tool=2753 |
| recompute:decrypted | pass | claim=65 tool=65 |
| recompute:attack | pass | claim='factor_modulus' tool='factor_modulus' |
| recompute:verified | pass | claim=True tool=True |
| recompute:phi | pass | claim=3120 tool=3120 |
| scope:no_overclaim | pass | summary is within scope |

## Recomputed values

```json
{
  "recompute:factors": true,
  "recompute:private_exponent": true,
  "recompute:decrypted": true,
  "recompute:attack": true,
  "recompute:verified": true,
  "recompute:phi": true
}
```

## Limitations

- Synthetic/test-key RSA only; bounded factoring does not prove a production key is weak.
- A 'none' attack means the bounded tools did not recover a key, not that the key is secure.

## Release rule

An artifact is released only when every check passes and all factual claims match deterministic tool evidence. If this report says NOT RELEASED, treat the result as a failed verification or a negative result, not as a validated attack.

## Reproduction

```bash
caw verify-artifact reports/audit-rsa-2027-01-01T170621.943Z-1a61e2/artifact.json
```
