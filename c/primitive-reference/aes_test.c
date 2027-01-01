#include "aes.h"
#include <stdio.h>
#include <string.h>

static hexval(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int unhex(const char *hex, uint8_t *out, size_t n) {
    if (strlen(hex) != n * 2) return 0;
    for (size_t i = 0; i < n; i++) {
        int hi = hexval(hex[2 * i]);
        int lo = hexval(hex[2 * i + 1]);
        if (hi < 0 || lo < 0) return 0;
        out[i] = (uint8_t)((hi << 4) | lo);
    }
    return 1;
}

static void print_hex(const uint8_t *data, size_t n) {
    for (size_t i = 0; i < n; i++) printf("%02x", data[i]);
}

int main(void) {
    const char *key_hex = "000102030405060708090a0b0c0d0e0f";
    const char *in_hex = "00112233445566778899aabbccddeeff";
    const char *expected = "69c4e0d86a7b0430d8cdb78070b4c55a";

    uint8_t key[16], in[16], out[16];
    if (!unhex(key_hex, key, 16) || !unhex(in_hex, in, 16)) {
        fprintf(stderr, "bad test vector input\n");
        return 2;
    }
    aes128_encrypt_block(key, in, out);
    char actual[33];
    for (size_t i = 0; i < 16; i++) sprintf(actual + 2 * i, "%02x", out[i]);
    actual[32] = '\0';

    if (strcmp(actual, expected) != 0) {
        printf("AES-128 KAT FAIL\n expected %s\n actual   %s\n", expected, actual);
        return 1;
    }
    printf("AES-128 KAT PASS\n");
    return 0;
}