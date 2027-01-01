# Verification and release gate

## Principles

- **Code computes; the model proposes.** LLM/planner output is not trusted for
  arithmetic, factor lists, keys, validity decisions, or scores.
- **Contract first.** Every artifact must satisfy the contract's input/output and
  scope rules.
- **Provenance.** Factual claims must map to deterministic tool evidence.
- **Independent recomputation.** The verifier recomputes values; it does not
  re-run the agent's prose or trust confidence labels.
- **Fail closed.** Missing fields, type errors, unknown evidence tools, or
  mismatches fail the artifact. Negative results (e.g., "Wiener did not apply")
  are valid if they match the tool.

## Checks

1. **Contract coverage** — every `output_required` field exists and has the
   declared type (`bool` is not accepted as `int`, etc.).
2. **Provenance** — every evidence key is a registered tool; evidence is present
   for claims that require it.
3. **Recomputation** by contract:
   - `analyze-cipher`: plaintext/key/period equal `crack_vigenere` output
     (or a known-key decryption when a key was supplied).
   - `audit-rsa`: factors/private exponent/decrypted/attack/verified/phi equal
     `rsa_audit`; factor list consistent with `factor_modulus` when no attack
     produced factors.
   - `audit-zk`: `valid`, `under_constrained`, and `challenge_ok` equal
     `verify_zk_circuit`.
   - `assess-sidechannel`: leakage result/correlation/bit list equal the
     leakage tool; padding `oracle_leaks` equals the padding tool.
   - `plan-pqc-migration`: inventory count, readiness score, and phase count
     equal the inventory/readiness/plan tools.
   - `run-benchmark`: score/total/duration equal the benchmark tool output.
   - `verify-artifact`: output shape is a valid verification result.
4. **Scope guard** — summaries containing prohibited overclaims (e.g.,
   "breaks all production systems") fail.
5. **Release rule** — all checks must pass. Otherwise the report is `failed` /
   `NOT RELEASED`, and the orchestrator feeds failures back for up to two
   revisions.

## Revision loop

```
execute -> verify -> [fail] -> feedback -> execute (attempt 2/3)
                         |-> [pass] -> release
```

Agents receive the failed check details in `context["verification"]["checks"]`
where supported. Deterministic agents may widen search bounds or re-run tools;
they still cannot release without a passing gate.

## Reports

`reports/<run-id>/verification.md` contains:

- status, contract, agent, attempts, inputs;
- claims and evidence summaries;
- every check with pass/fail and detail;
- recomputed values;
- limitations;
- release rule and reproduction command.

`artifact.json` is the machine-readable artifact; `state.json` records the state
graph. The same checks run on saved artifacts via
`caw verify-artifact reports/<run-id>/artifact.json`.

## Adding a tool/contract

- Implement a pure function; add a known-answer/synthetic test.
- Register the tool schema and `_TOOL_FUNCTIONS` entry.
- If a contract exposes a claim, add recomputation logic and a negative test
  (tampered claim must fail).
- Update knowledge packs and the tool table.

## Limitations

This is a contract/evidence gate, not a formal proof system or a complete
security audit. It cannot detect a wrong tool implementation if both the agent
and verifier use the same buggy code; independent tests and code review are
still required. Factoring/leakage/PQC results are bounded or synthetic as
documented by each tool.