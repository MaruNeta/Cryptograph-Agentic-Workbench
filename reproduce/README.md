# Reproduction scripts

Each script is self-contained, uses the repository root, and prints a verified
artifact/report summary.

```bash
reproduce/vigenere-basic/run.sh
reproduce/rsa-wiener/run.sh
reproduce/zk-underconstrained/run.sh
reproduce/pqc-inventory/run.sh
```

Expected outcomes:

- `vigenere-basic`: recovers key `CAW` and a period-3 key from a synthetic
  Vigenère ciphertext; the report is written under `reports/`.
- `rsa-wiener`: recovers the small private exponent and decrypts the test
  ciphertext (attack `wiener`).
- `zk-underconstrained`: reports `valid=false` with wire 3 under-constrained.
- `pqc-inventory`: inventories the sample service and emits a 5-phase plan.

These scripts use `python3 -m caw` and therefore work after installing the
package or from a checkout with `PYTHONPATH`/cwd set to the repository root.
They require only the Python standard library for the default path.

For a saved artifact:

```bash
caw verify-artifact reports/<run-id>/artifact.json
```

The verification gate must report `valid: true` for a released artifact; a
negative result (e.g., an invalid ZK circuit) is still a successful audit if the
report matches the deterministic tool.