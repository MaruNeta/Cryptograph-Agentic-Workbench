#ifndef AES128_REFERENCE_H
#define AES128_REFERENCE_H

#include <stdint.h>

/* Encrypt one 16-byte block with a 128-bit key (AES-128, ECB primitive). */
void aes128_encrypt_block(const uint8_t key[16], const uint8_t in[16], uint8_t out[16]);

#endif