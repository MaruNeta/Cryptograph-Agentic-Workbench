# Verification Report — analyze-cipher-2027-01-01T174206.879Z-826b13

**Status:** released  
**Contract:** `analyze-cipher`  
**Agent:** `CipherAnalyst`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:42:06.949Z

## Inputs

| Input | Value |
| --- | --- |
| text | "LXFOPVEFRNHR" |
| alphabet | "upper" |
| max_period | 24 |

## Claims

| Claim | Value |
| --- | --- |
| plaintext | YKSBCIRSEAUE |
| method | vigenere_column_chi2_simulated_annealing |
| confidence | 0.55 |
| key | N |
| period | 1 |
| summary | Recovered a 1-character Vigenère key with chi-squared 26.16; confidence 0.55. The plaintext is a hypothesis unless a known plaintext is supplied. |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| crack_vigenere | {"ok": true, "key": "N", "period": 1, "plaintext": "YKSBCIRSEAUE"} |
| index_of_coincidence | {"ok": true} |
| friedman_estimate | {"estimate": -2.609395973154364, "ic": 0.030303030303030304, "length": 12, "candidates": []} |
| kasiski_examination | {"ngram_size": 3, "repeated_ngrams": [], "periods": [], "note": "Kasiski suggests candidate periods; confirm with IC/chi-squared."} |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.plaintext | pass | present with type str |
| coverage:claims.method | pass | present with type str |
| coverage:claims.confidence | pass | present with type float |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:plaintext | pass | claim='YKSBCIRSEAUE' tool='YKSBCIRSEAUE' |
| recompute:key | pass | claim='N' tool='N' |
| recompute:period | pass | claim=1 tool=1 |
| recompute:ok | pass | crack tool status is consistent |
| scope:no_overclaim | pass | summary is within scope |

## Recomputed values

```json
{
  "recompute:plaintext": true,
  "recompute:key": true,
  "recompute:period": true,
  "recompute:ok": true
}
```

## Limitations

- Key/period are model hypotheses scored by English chi-squared; verify with a known plaintext when available.
- Short texts and non-English languages are out of scope.

## Release rule

An artifact is released only when every check passes and all factual claims match deterministic tool evidence. If this report says NOT RELEASED, treat the result as a failed verification or a negative result, not as a validated attack.

## Reproduction

```bash
caw verify-artifact reports/analyze-cipher-2027-01-01T174206.879Z-826b13/artifact.json
```
