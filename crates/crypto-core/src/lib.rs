//! Small deterministic classical-cipher and RSA-helpers for CAW.
//!
//! This is a reference library: constant-time/side-channel hardening is out of
//! scope, and RSA helpers are intended for test/CTF-sized parameters.

const ALPHABET: &[u8; 26] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ";

fn shift_up(c: u8, k: u8) -> u8 {
    ALPHABET[((c - b'A' + k) % 26) as usize]
}

fn shift_down(c: u8, k: u8) -> u8 {
    ALPHABET[((c - b'A' + 26 - (k % 26)) % 26) as usize]
}

/// Vigenère encryption over ASCII A-Z; non-letters are preserved.
pub fn vigenere_encrypt(text: &str, key: &str) -> String {
    let key = key.as_bytes();
    assert!(!key.is_empty(), "key must not be empty");
    let mut ki = 0usize;
    let mut out = String::with_capacity(text.len());
    for &b in text.as_bytes() {
        if b.is_ascii_alphabetic() {
            let base = if b.is_ascii_uppercase() { b'A' } else { b'a' };
            let upper = b.to_ascii_uppercase();
            let shifted = if base == b'A' {
                shift_up(upper, key[ki % key.len()] % 26)
            } else {
                shift_up(upper, key[ki % key.len()] % 26).to_ascii_lowercase()
            };
            out.push(shifted as char);
            ki += 1;
        } else {
            out.push(b as char);
        }
    }
    out
}

/// Vigenère decryption over ASCII A-Z; non-letters are preserved.
pub fn vigenere_decrypt(text: &str, key: &str) -> String {
    let key = key.as_bytes();
    assert!(!key.is_empty(), "key must not be empty");
    let mut ki = 0usize;
    let mut out = String::with_capacity(text.len());
    for &b in text.as_bytes() {
        if b.is_ascii_alphabetic() {
            let base = if b.is_ascii_uppercase() { b'A' } else { b'a' };
            let upper = b.to_ascii_uppercase();
            let shifted = if base == b'A' {
                shift_down(upper, key[ki % key.len()] % 26)
            } else {
                shift_down(upper, key[ki % key.len()] % 26).to_ascii_lowercase()
            };
            out.push(shifted as char);
            ki += 1;
        } else {
            out.push(b as char);
        }
    }
    out
}

/// Normalized index of coincidence for A-Z letters.
pub fn index_of_coincidence(text: &str) -> f64 {
    let mut counts = [0usize; 26];
    let mut n = 0usize;
    for &b in text.as_bytes() {
        if b.is_ascii_uppercase() {
            counts[(b - b'A') as usize] += 1;
            n += 1;
        } else if b.is_ascii_lowercase() {
            counts[(b.to_ascii_uppercase() - b'A') as usize] += 1;
            n += 1;
        }
    }
    if n < 2 {
        return 0.0;
    }
    let numerator: u128 = counts.iter().map(|&c| (c as u128) * (c as u128 - 1)).sum();
    let denominator = (n as u128) * (n as u128 - 1);
    numerator as f64 / denominator as f64
}

fn mod_pow(mut base: u64, mut exp: u64, modulus: u64) -> u64 {
    if modulus == 1 {
        return 0;
    }
    let mut result = 1u64;
    base %= modulus;
    while exp > 0 {
        if exp & 1 == 1 {
            result = (result as u128 * base as u128 % modulus as u128) as u64;
        }
        base = (base as u128 * base as u128 % modulus as u128) as u64;
        exp >>= 1;
    }
    result
}

#[allow(dead_code)]
fn mod_inverse(a: u64, m: u64) -> Option<u64> {
    let (mut old_r, mut r) = (a as i128, m as i128);
    let (mut old_s, mut s) = (1i128, 0i128);
    while r != 0 {
        let q = old_r / r;
        let tmp = old_r - q * r;
        old_r = r;
        r = tmp;
        let tmp_s = old_s - q * s;
        old_s = s;
        s = tmp_s;
    }
    if old_r != 1 {
        return None;
    }
    let result = old_s.rem_euclid(m as i128);
    Some(result as u64)
}

fn is_prime(n: u64) -> bool {
    if n < 2 {
        return false;
    }
    for p in [2u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37] {
        if n % p == 0 {
            return n == p;
        }
    }
    let mut d = n - 1;
    let mut s = 0u32;
    while d % 2 == 0 {
        d /= 2;
        s += 1;
    }
    for &a in &[2u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37] {
        if a >= n {
            continue;
        }
        let mut x = mod_pow(a, d, n);
        if x == 1 || x == n - 1 {
            continue;
        }
        let mut composite = true;
        for _ in 0..s - 1 {
            x = (x as u128 * x as u128 % n as u128) as u64;
            if x == n - 1 {
                composite = false;
                break;
            }
        }
        if composite {
            return false;
        }
    }
    true
}

fn isqrt_u128(n: u128) -> u128 {
    if n < 2 {
        return n;
    }
    let mut x = n;
    let mut y = (x + 1) / 2;
    while y < x {
        x = y;
        y = (x + n / x) / 2;
    }
    x
}

/// Wiener attack: recover (d, p, q) when d is small enough.
pub fn wiener_attack(e: u64, n: u64) -> Option<(u64, u64, u64)> {
    if n == 0 || e == 0 || e >= n {
        return None;
    }
    let (mut h_prev2, mut h_prev1) = (0u128, 1u128);
    let (mut k_prev2, mut k_prev1) = (1u128, 0u128);
    let mut num = e as u128;
    let mut den = n as u128;
    while den != 0 {
        let a = num / den;
        let h = a * h_prev1 + h_prev2;
        let k = a * k_prev1 + k_prev2;
        if k != 0 {
                    let d_candidate = k; // convergent denominator = d
                    let k_candidate = h; // convergent numerator = k (phi multiplier)
                    let ed = (e as u128) * d_candidate;
                    if k_candidate != 0 && ed > 0 && (ed - 1) % k_candidate == 0 {
                        let phi = (ed - 1) / k_candidate;
                        if phi > 0 {
                            let s = n as u128 + 1 - phi;
                            let disc = s * s - 4 * (n as u128);
                            let root = isqrt_u128(disc);
                            if root * root == disc {
                                let numerator = s - root;
                                if numerator % 2 == 0 {
                                    let p = numerator / 2;
                                    if p > 1 && (n as u128) % p == 0 {
                                        let q = (n as u128) / p;
                                        if p * q == n as u128 && is_prime(p as u64) && is_prime(q as u64) {
                                            if ed % phi == 1 {
                                                return Some((d_candidate as u64, p as u64, q as u64));
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
        let next_num = den;
        let next_den = num % den;
        h_prev2 = h_prev1;
        h_prev1 = h;
        k_prev2 = k_prev1;
        k_prev1 = k;
        num = next_num;
        den = next_den;
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn vigenere_roundtrip() {
        let plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG";
        let ciphertext = vigenere_encrypt(plaintext, "CAW");
        assert_eq!(vigenere_decrypt(&ciphertext, "CAW"), plaintext);
        assert_ne!(ciphertext, plaintext);
    }

    #[test]
    fn coincidence_english_exceeds_random() {
        let english = "THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. ".repeat(20);
        let random: String = (0..english.len())
            .map(|i| (b'A' + ((i * 7 + 3) % 26) as u8) as char)
            .collect();
        assert!(index_of_coincidence(&english) > index_of_coincidence(&random) + 0.01);
    }

    #[test]
    fn wiener_recovers_small_private_exponent() {
        let p = 1000003u64;
        let q = 1000033u64;
        let phi = (p - 1) * (q - 1);
        let mut d = 127u64;
        while d % 2 == 0 || mod_inverse(d, phi).is_none() {
            d += 2;
        }
        let e = mod_inverse(d, phi).unwrap();
        let n = p * q;
        let (got_d, got_p, got_q) = wiener_attack(e, n).expect("wiener should succeed");
        assert_eq!(got_d, d);
        assert_eq!(got_p, p);
        assert_eq!(got_q, q);
    }
}