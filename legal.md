# Legal and ethical use

CAW is a research/audit workbench for cryptographic analysis. All attack,
factorization, padding-oracle, side-channel, and circuit-check code is intended
for:

- synthetic/test keys and test vectors;
- CTF and training exercises;
- systems you own or have **explicit written authorization** to test;
- isolated lab environments.

## Prohibited use

Do not use CAW, or any tool/function in this repository, to attack, intercept,
decrypt, or test systems without prior authorization. Do not use it to access
production data, credentials, or infrastructure you do not own or control. Do
not use it for malicious purposes or to evade monitoring/controls. The maintainers
are not responsible for misuse.

## Responsibilities

- You are responsible for complying with all applicable laws, regulations, and
  contractual terms, including computer-misuse, privacy, export-control, and
  cryptographic regulations in your jurisdiction.
- Obtain written authorization and define scope, time windows, and escalation
  procedures before testing any real system.
- Use safe harbors/responsible-disclosure processes for vulnerabilities; do not
  exfiltrate data beyond what is necessary to demonstrate a finding.
- Treat all outputs as potentially sensitive. Reports may contain keys, plaintext,
  or vulnerable configurations; store and share them appropriately.

## No warranty / no guarantee

This software is provided "as is", without warranty of any kind, express or
implied. Cryptographic implementations and test results are not a substitute for
review by qualified security engineers, formal verification, or certified
hardware/firmware testing. A negative result is not proof that a system is secure.

## Licensing

See `LICENSE` (if present) for code licensing. Third-party tools/datasets retain
their own licenses; public benchmarks are not bundled. Add a license for any
vendored material before distribution.