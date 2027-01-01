# Sample service

This directory is a synthetic example for CAW's PQC inventory and migration
planning. It contains legacy algorithm identifiers and a note of the intended
post-quantum direction.

- Current key exchange: X25519.
- Current signatures: ECDSA P-256.
- Current symmetric crypto: AES-128-GCM.
- Legacy digests/ciphers: MD5, DES, RC4, SHA-1.
- Target direction: ML-KEM-768 for key encapsulation and ML-DSA-65 for
  signatures, with hybrid deployment during transition.

Do not use this code in production.