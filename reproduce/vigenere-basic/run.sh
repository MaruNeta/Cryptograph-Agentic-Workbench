#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

TEXT='THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. PEOPLE HAVE USED SECMESS CODES FOR CENTURIES TO PROTECT PRIVATE COMMUNICATION. A GOOD CIPHER SHOULD BE DIFFICULT TO BREAK EVEN WHEN AN ATTACKER KNOWS THE METHOD.'
CT="$(python3 -c "import sys; sys.path.insert(0, '.'); from caw.tools.classical import vigenere_encrypt; print(vigenere_encrypt(sys.argv[1], 'CAW'))" "$TEXT")"

python3 -m caw analyze-cipher --text "$CT" --max-period 12 --json