# Verification Report — analyze-cipher-2027-01-01T173737.804Z-73a0b2

**Status:** released  
**Contract:** `analyze-cipher`  
**Agent:** `CipherAnalyst`  
**Attempts:** 1  
**Generated:** 2027-01-01T17:37:38.789Z

## Inputs

| Input | Value |
| --- | --- |
| text | "VHA JIOVONA OB VHA OOPKVWVIKP FKT CNAPPQGNCPDA IO NOJI AJF IJVENGSPKNC. REKRLA JARG UOGD OGCIGSO EOZGS BQR YGNPWREGS PQ PNQTAET LTIRCTA EOIOUJKCWVIKP. A CQOZ EILJEN UHKWLZ DE ZKFBKCQNT PQ BNGAG GVAP WDGN WP APVAYMEN MNKYS PJE IGTDQD. IQDATN YTYLVOCTALJY NGLEGS KP MWVHAOAPKCWN AOUUIRTEQNO CNZ EANGFQN IIRLAOEJVAPKOJ. VEOV VAETKTS WPD ZGTATMEPIOVIY VOKNS DGLL WS RGREHY YNAEOS SKTDQUP VRQUTEPG W UIJILA OOZGL. PJE LTIJEILNEZ CPLTOWEH EU TK NEP EOZG CKOPQVE WPD PJE IQDAN ETRLWKN." |
| alphabet | "upper" |
| max_period | 12 |

## Claims

| Claim | Value |
| --- | --- |
| plaintext | THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. PEOPLE HAVE USED SECMESS CODES FOR CENTURIES TO PROTECT PRIVATE COMMUNICATION. A GOOD CIPHER SHOULD BE DIFFICULT TO BREAK EVEN WHEN AN ATTACKER KNOWS THE METHOD. MODERN CRYPTOGRAPHY RELIES ON MATHEMATICAL ASSUMPTIONS AND CAREFUL IMPLEMENTATION. TEST VECTORS AND DETERMINISTIC TOOLS HELP US VERIFY CLAIMS WITHOUT TRUSTING A SINGLE MODEL. THE PRINCIPLED APPROACH IS TO LET CODE COMPUTE AND THE MODEL EXPLAIN. |
| method | vigenere_column_chi2_simulated_annealing |
| confidence | 0.7 |
| key | CAW |
| period | 3 |
| summary | Recovered a 3-character Vigenère key with chi-squared 41.39; confidence 0.70. The plaintext is a hypothesis unless a known plaintext is supplied. |

## Evidence (deterministic tool outputs)

| Tool | Result summary |
| --- | --- |
| crack_vigenere | {"ok": true, "key": "CAW", "period": 3, "plaintext": "THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. PEOPLE HAVE USED SECMESS CODES FOR CENTURIES TO PROTECT PRIVATE COMMUNICATION. A GOOD CIPHER SHOULD BE DIFFICULT TO BREAK EVEN WHEN AN ATTACKER KNOWS THE METHOD. MODERN CRYPTOGRAPHY RELIES ON MATHEMATICAL ASSUMPTIONS AND CAREFUL IMPLEMENTATION. TEST VECTORS AND DETERMINISTIC TOOLS HELP US VERIFY CLAIMS WITHOUT TRUSTING A SINGLE MODEL. THE PRINCIPLED APPROACH IS TO LET CODE COMPUTE AND THE MODEL EXPLAIN."} |
| index_of_coincidence | {"ok": true} |
| friedman_estimate | {"estimate": 2.698404963950327, "ic": 0.04812967581047382, "length": 401, "candidates": [{"period": 3, "distance": 0.30159503604967286}, {"period": 2, "distance": 0.6984049639503271}, {"period": 4, "distance": 1.3015950360496729}, {"period": 1, "distance": 1.6984049639503271}, {"period": 5, "dist... |
| kasiski_examination | {"ngram_size": 3, "repeated_ngrams": [{"ngram": "VHA", "positions": [0, 12, 222], "gaps": [12], "gcd": 12}, {"ngram": "WVI", "positions": [20, 122], "gaps": [102], "gcd": 102}, {"ngram": "VIK", "positions": [21, 123], "gaps": [102], "gcd": 102}, {"ngram": "IKP", "positions": [22, 124], "gaps": [1... |

## Verification checks

| Check | Status | Detail |
| --- | --- | --- |
| coverage:claims.plaintext | pass | present with type str |
| coverage:claims.method | pass | present with type str |
| coverage:claims.confidence | pass | present with type float |
| coverage:evidence | pass | present with type dict |
| provenance:known_tools | pass | all evidence keys are known tools |
| recompute:plaintext | pass | claim='THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. PEOPLE HAVE USED SECMESS CODES FOR CENTURIES TO PROTECT PRIVATE COMMUNICATION. A GOOD CIPHER SHOULD BE DIFFICULT TO BREAK EVEN WHEN AN ATTACKER KNOWS THE METHOD. MODERN CRYPTOGRAPHY RELIES ON MATHEMATICAL ASSUMPTIONS AND CAREFUL IMPLEMENTATION. TEST VECTORS AND DETERMINISTIC TOOLS HELP US VERIFY CLAIMS WITHOUT TRUSTING A SINGLE MODEL. THE PRINCIPLED APPROACH IS TO LET CODE COMPUTE AND THE MODEL EXPLAIN.' tool='THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. PEOPLE HAVE USED SECMESS CODES FOR CENTURIES TO PROTECT PRIVATE COMMUNICATION. A GOOD CIPHER SHOULD BE DIFFICULT TO BREAK EVEN WHEN AN ATTACKER KNOWS THE METHOD. MODERN CRYPTOGRAPHY RELIES ON MATHEMATICAL ASSUMPTIONS AND CAREFUL IMPLEM |
| recompute:key | pass | claim='CAW' tool='CAW' |
| recompute:period | pass | claim=3 tool=3 |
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
caw verify-artifact reports/analyze-cipher-2027-01-01T173737.804Z-73a0b2/artifact.json
```
