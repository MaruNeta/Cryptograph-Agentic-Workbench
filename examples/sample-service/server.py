"""Sample service for PQC inventory exercises. Synthetic, non-production."""
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

# Key exchange uses X25519 today.
shared = X25519PrivateKey.generate().exchange(b"peer-public-key")

# Symmetric data protection uses AES-128-GCM in this example.
aead = AESGCM(b"0" * 16)

# Digest for a non-sensitive checksum.
digest = hashes.Hash(hashes.SHA256())
digest.update(b"sample")