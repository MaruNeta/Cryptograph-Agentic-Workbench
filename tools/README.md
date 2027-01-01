# Deterministic tool layer

CAW exposes 18 deterministic tools through a Python API and an MCP-compatible
JSON-RPC interface. Tools are pure functions from JSON-serializable parameters
to JSON-serializable results; random refinement is seeded.

| Tool | Purpose |
| --- | --- |
| `index_of_coincidence` | Normalized IC for candidate key-length analysis. |
| `kasiski_examination` | Repeated n-grams and GCD-derived candidate periods. |
| `friedman_estimate` | IC-based key-length estimate. |
| `chi_squared` | English-frequency score (lower is better). |
| `crack_vigenere` | Per-column chi-squared search + seeded annealing. |
| `factor_modulus` | Trial division + bounded Pollard rho. |
| `wiener_attack` | Continued-fraction attack for small private exponents. |
| `small_exponent_attack` | Exact integer e-th root (textbook RSA). |
| `common_modulus_attack` | Same message under coprime exponents. |
| `rsa_audit` | Bounded composite audit with decryption/re-encryption checks. |
| `verify_zk_circuit` | R1CS-style constraints, under-constrained wires, Fiat-Shamir. |
| `run_side_channel_leakage_test` | Synthetic single-bit Pearson leakage test. |
| `check_padding_oracle` | In-process PKCS#1 v1.5 oracle-mode simulation. |
| `inventory_crypto_algorithms` | Static algorithm-identifier inventory. |
| `compare_pqc_readiness` | Transparent weighted readiness score. |
| `plan_pqc_migration` | Phased migration plan with exit criteria. |
| `run_benchmark` | Synthetic benchmark, scores, baseline comparison, latency. |
| `verify_artifact` | Contract coverage + deterministic recomputation. |

## Calling

Python:

```python
from caw.tools.registry import call_tool, TOOL_SCHEMAS
print(call_tool("factor_modulus", {"n": 3233}))
```

MCP/JSON-RPC (see the Go server for a stdio example):

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"factor_modulus","arguments":{"n":"3233"}}}
```

## Adding a tool

1. Implement a pure function in `caw/tools/` with a clear input/output contract.
2. Register it in `_TOOL_FUNCTIONS` and `TOOL_SCHEMAS` in `registry.py`.
3. Add a test with a known-answer vector or a synthetic case.
4. If it supports a contract claim, add recomputation logic in `verification.py`.
5. Update this table and the relevant knowledge pack.

## Safety

Tools attack/test synthetic keys, CTF-style data, and authorized lab targets.
Do not point them at production systems or third-party services without written
authorization. See `../legal.md`.