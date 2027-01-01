# Verification Report — plan-pqc-migration-2027-01-01T173615.374Z-7040d3

**Status:** released  
**Contract:** `plan-pqc-migration`  
**Agent:** `PQCMigrator`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:36:15.389Z

## Inputs

| Input | Value |
| --- | --- |
| path | "examples/sample-service" |

## Claims

| Claim | Value |
| --- | --- |
| inventory_count | 11 |
| readiness_score | 32.73 |
| phases | [{"phase": 1, "name": "Inventory and scope", "priority": "high", "actions": ["Reconcile inventory entries with architecture/data-flow review", "Identify key exchange, signatures, and symmetric boundaries"], "exit_criteria": "Every High-priority identifier has an owner and a usage note"}, {"phase": 2, "name": "Prioritize and design hybrid migration", "priority": "high", "actions": ["Replace legacy KEM/signature primitives with ML-KEM/ML-DSA or hybrid schemes", "Define crypto-agility and certificate/protocol changes"], "exit_criteria": "Migration map covers all High-priority gaps with rollback plans"}, {"phase": 3, "name": "Pilot in a non-production service", "priority": "high", "actions": ["Run interop, performance, and failure-mode tests", "Verify hybrid key exchange and signature verif... |
| gaps | [{"algorithm": "rsa", "file": "auth.js", "line": 5, "priority": "high", "reason": "legacy algorithm in inventory"}, {"algorithm": "ECDSA", "file": "auth.js", "line": 7, "priority": "high", "reason": "legacy algorithm in inventory"}, {"algorithm": "md5", "file": "auth.js", "line": 11, "priority": "high", "reason": "legacy algorithm in inventory"}, {"algorithm": "SHA-1", "file": "legacy-crypto.c", "line": 10, "priority": "high", "reason": "legacy algorithm in inventory"}, {"algorithm": "x25519", "file": "server.py", "line": 4, "priority": "high", "reason": "legacy algorithm in inventory"}, {"algorithm": "X25519", "file": "server.py", "line": 6, "priority": "high", "reason": "legacy algorithm in inventory"}] |
| algorithm_counts | {"signature": 3, "hash": 2, "key-encapsulation": 3, "symmetric": 3} |
| status_counts | {"legacy": 6, "post-quantum": 2, "quantum-resistant-symmetric": 2, "transitional": 1} |
| summary | Found 11 algorithm identifier(s); PQC readiness score 32.73/100; 6 high-priority gap(s). |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| inventory_crypto_algorithms | {"ok": true} |
| compare_pqc_readiness | {"total": 11, "readiness_score": 32.73} |
| plan_pqc_migration | {"ok": true, "inventory_count": 11, "readiness_score": 32.73} |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.inventory_count | pass | present with type int |
| coverage:claims.readiness_score | pass | present with type float |
| coverage:claims.phases | pass | present with type list |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:inventory_count | pass | inventory count mismatch |
| recompute:readiness_score | pass | readiness score mismatch |
| recompute:phases | pass | phase count mismatch |
| scope:no_overclaim | pass | summary is within scope |

## Recomputed values

```json
{
  "recompute:inventory_count": true,
  "recompute:readiness_score": true,
  "recompute:phases": true
}
```

## Limitations

- Static identifier inventory only; it cannot prove key sizes, usage, or data flow.
- No claim that the codebase is quantum-safe.

## Release rule

An artifact is released only when every check passes and all factual claims match deterministic tool evidence. If this report says NOT RELEASED, treat the result as a failed verification or a negative result, not as a validated attack.

## Reproduction

```bash
caw verify-artifact reports/plan-pqc-migration-2027-01-01T173615.374Z-7040d3/artifact.json
```
