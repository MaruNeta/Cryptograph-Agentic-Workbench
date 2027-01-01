#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

# 124-bit RSA modulus with a very small private exponent (Wiener's bound).
N=10633823966279327363694553002502260713
E=519152362400635838977694154394234423
C=9898255327945772888047756534393592297

python3 -m caw audit-rsa --n "$N" --e "$E" --c "$C" --max-iterations 300 --json