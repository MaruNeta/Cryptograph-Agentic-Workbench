# Verification Report — verify-artifact-2027-01-01T170820.129Z-2f873c

**Status:** released  
**Contract:** `verify-artifact`  
**Agent:** `Verifier`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:08:20.136Z

## Inputs

| Input | Value |
| --- | --- |
| artifact_path | "C:\\Users\\ARTHA\\Downloads\\Cryptograph\\cryptographic-agent-workbench\\reports\\analyze-cipher-2027-01-01T170601.021Z-f6fc72\\artifact.json" |

## Claims

| Claim | Value |
| --- | --- |
| valid | true |
| summary | artifact satisfies contract and deterministic evidence |
| checks | [{"name": "coverage:claims.plaintext", "status": "pass", "detail": "present with type str"}, {"name": "coverage:claims.method", "status": "pass", "detail": "present with type str"}, {"name": "coverage:claims.confidence", "status": "pass", "detail": "present with type float"}, {"name": "coverage:evidence", "status": "pass", "detail": "present with type dict"}, {"name": "provenance:known_tools", "status": "pass", "detail": "all evidence keys are known tools"}, {"name": "recompute:plaintext", "status": "pass", "detail": "claim='THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. PEOPLE HAVE USED SECMESS CODES FOR CENTURIES TO PROTECT PRIVATE COMMUNICATION. A GOOD CIPHER SHOULD BE DIFFICULT TO BREAK EVEN WHEN AN ATTACKER KNOWS THE METHOD. MODERN CRYPTOGRAPHY RELIES ON MA... |
| recomputed | {"recompute:plaintext": true, "recompute:key": true, "recompute:period": true, "recompute:ok": true} |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| verify_artifact | {"valid": true} |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.valid | pass | present with type bool |
| coverage:claims.summary | pass | present with type str |
| coverage:claims.checks | pass | present with type list |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:verification_result | pass | verification output shape is valid |
| scope:no_overclaim | pass | summary is within scope |

## Recomputed values

```json
{
  "recompute:verification_result": true
}
```

## Limitations

- Verification checks CAW contracts and deterministic tool evidence; it is not a formal proof system.

## Release rule

An artifact is released only when every check passes and all factual claims match deterministic tool evidence. If this report says NOT RELEASED, treat the result as a failed verification or a negative result, not as a validated attack.

## Reproduction

```bash
caw verify-artifact reports/verify-artifact-2027-01-01T170820.129Z-2f873c/artifact.json
```
