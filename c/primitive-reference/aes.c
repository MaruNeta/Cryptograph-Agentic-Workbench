/*
 * Reference AES-128 ECB block encryption (FIPS-197).
 *
 * This is a small educational/reference implementation, not a constant-time
 * or side-channel-hardened library. Do not use it for production cryptography.
 */
#include "aes.h"
#include <string.h>

static uint8_t xtime(uint8_t x) {
    return (uint8_t)((uint8_t)(x << 1) ^ ((x >> 7) * 0x1b));
}

static uint8_t gmul(uint8_t a, uint8_t b) {
    uint8_t p = 0;
    for (int i = 0; i < 8; i++) {
        if (b & 1) p ^= a;
        uint8_t hi = (uint8_t)(a >> 7);
        a = (uint8_t)(a << 1);
        if (hi) a ^= 0x1b;
        b >>= 1;
    }
    return p;
}

static uint8_t ginv(uint8_t a) {
    if (a == 0) return 0;
    for (uint8_t x = 1; x < 256; x++) {
        if (gmul(a, x) == 1) return x;
    }
    return 0;
}

static uint8_t rotl8(uint8_t x, int n) {
    return (uint8_t)((uint8_t)(x << n) | (uint8_t)(x >> (8 - n)));
}

static uint8_t sbox(uint8_t a) {
    uint8_t inv = ginv(a);
    return (uint8_t)(inv ^ rotl8(inv, 1) ^ rotl8(inv, 2) ^ rotl8(inv, 3) ^ rotl8(inv, 4) ^ 0x63);
}

static const uint8_t rcon[11] = {0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36};

static void key_expansion(const uint8_t key[16], uint8_t rk[176]) {
    memcpy(rk, key, 16);
    for (int i = 16; i < 176; i += 4) {
        uint8_t t[4];
        memcpy(t, rk + i - 4, 4);
        if ((i / 4) % 4 == 0) {
            uint8_t old0 = t[0];
            t[0] = (uint8_t)(sbox(t[1]) ^ rcon[i / 16]);
            t[1] = sbox(t[2]);
            t[2] = sbox(t[3]);
            t[3] = sbox(old0);
        }
        for (int j = 0; j < 4; j++) {
            rk[i + j] = (uint8_t)(rk[i - 4 + j] ^ t[j]);
        }
    }
}

static void shift_rows(uint8_t s[16]) {
    uint8_t t[16];
    for (int r = 0; r < 4; r++) {
        for (int c = 0; c < 4; c++) {
            t[c * 4 + r] = s[((c + r) % 4) * 4 + r];
        }
    }
    memcpy(s, t, 16);
}

static void mix_columns(uint8_t s[16]) {
    for (int c = 0; c < 4; c++) {
        uint8_t a0 = s[4 * c + 0];
        uint8_t a1 = s[4 * c + 1];
        uint8_t a2 = s[4 * c + 2];
        uint8_t a3 = s[4 * c + 3];
        s[4 * c + 0] = (uint8_t)(gmul(a0, 2) ^ gmul(a1, 3) ^ a2 ^ a3);
        s[4 * c + 1] = (uint8_t)(a0 ^ gmul(a1, 2) ^ gmul(a2, 3) ^ a3);
        s[4 * c + 2] = (uint8_t)(a0 ^ a1 ^ gmul(a2, 2) ^ gmul(a3, 3));
        s[4 * c + 3] = (uint8_t)(gmul(a0, 3) ^ a1 ^ a2 ^ gmul(a3, 2));
    }
}

void aes128_encrypt_block(const uint8_t key[16], const uint8_t in[16], uint8_t out[16]) {
    uint8_t rk[176];
    uint8_t s[16];
    key_expansion(key, rk);
    memcpy(s, in, 16);
    for (int i = 0; i < 16; i++) s[i] ^= rk[i];

    for (int round = 1; round < 10; round++) {
        for (int i = 0; i < 16; i++) s[i] = sbox(s[i]);
        shift_rows(s);
        mix_columns(s);
        for (int i = 0; i < 16; i++) s[i] ^= rk[round * 16 + i];
    }

    for (int i = 0; i < 16; i++) s[i] = sbox(s[i]);
    shift_rows(s);
    for (int i = 0; i < 16; i++) s[i] ^= rk[160 + i];
    memcpy(out, s, 16);
}