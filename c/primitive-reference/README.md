# C primitive reference: AES-128 + known-answer test

This directory contains a small educational AES-128 ECB block implementation and
a FIPS-197 known-answer test (KAT). It is reference code, not a constant-time or
side-channel-hardened library.

## Build/test

With GCC/Clang and make:

```bash
make
make test
```

Expected output:

```text
AES-128 KAT PASS
```

With Zig's C compiler (useful where `gcc`/`make` are unavailable, e.g. minimal
Windows environments):

```bash
python3 -m ziglang cc -std=c11 -O2 -Wall -Wextra aes_test.c aes.c -o aes_test.exe
./aes_test.exe
```

Or with a local Zig binary:

```bash
zig cc -std=c11 -O2 -Wall -Wextra aes_test.c aes.c -o aes_test.exe
./aes_test.exe
```

## Files

- `aes.h` / `aes.c` — AES-128 block encryption (FIPS-197).
- `aes_test.c` — FIPS-197 Appendix C.1 KAT.
- `Makefile` — build/test/clean targets.

## Limitations

- ECB single block only; no padding, modes, key management, or side-channel
  hardening.
- The S-box is computed at runtime (GF inverse + affine transform) for
  brevity; it is not optimized or constant-time.
- This component is not used by the Python/Go orchestration path.
- In this environment `zig cc` hangs during compilation and no GCC/Clang/make is
installed, so the C KAT is not built here. Run `make test` on a host with a C
toolchain to verify it.