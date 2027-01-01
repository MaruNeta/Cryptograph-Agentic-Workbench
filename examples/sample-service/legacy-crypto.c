#include <stdint.h>
#include <stddef.h>

/* Reference primitives for a small lab firmware. Synthetic, non-production. */

/* Obsolete stream cipher and block cipher are still referenced here. */
void legacy_rc4(const uint8_t *in, size_t len, uint8_t *out);
void des_ecb_encrypt(const uint8_t *block, uint8_t out[8]);

/* SHA-1 is used only for a legacy cache key. */
void sha1_digest(const uint8_t *msg, size_t len, uint8_t out[20]);