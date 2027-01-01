import json
from pathlib import Path

from caw.tools.classical import (
    crack_vigenere,
    index_of_coincidence,
    vigenere_decrypt,
    vigenere_encrypt,
)

ROOT = Path(__file__).resolve().parents[1]


def _task(task_id):
    tasks = json.loads((ROOT / "benchmarks" / "tasks.json").read_text())
    entries = tasks["tasks"] if isinstance(tasks, dict) else tasks
    return next(t for t in entries if t["id"] == task_id)


def test_vigenere_roundtrip_preserves_case_and_punctuation():
    plaintext = "ATTACK AT DAWN! MEET ME AT THE RIVER."
    ciphertext = vigenere_encrypt(plaintext, "LEMON")
    assert ciphertext != plaintext
    assert vigenere_decrypt(ciphertext, "LEMON") == plaintext
    assert ciphertext.count("!") == 1


def test_vigenere_lower_alphabet_roundtrip():
    plaintext = "attack at dawn!"
    ciphertext = vigenere_encrypt(plaintext, "lemon", alphabet="lower")
    assert ciphertext != plaintext
    assert vigenere_decrypt(ciphertext, "lemon", alphabet="lower") == plaintext


def test_vigenere_cracker_recovers_known_key():
    task = _task("vigenere-caw-01")
    ciphertext = task["input"]["text"]
    result = crack_vigenere(ciphertext, max_period=12)
    assert result["ok"] is True
    assert result["key"] == "CAW"
    assert result["period"] == 3
    assert result["plaintext"] == task["expected"]["plaintext"]


def test_index_of_coincidence_distinguishes_english_from_noise():
    english = "THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. " * 20
    noisy = "".join(chr(65 + (i * 7 + 3) % 26) for i in range(len(english)))
    assert index_of_coincidence(english) > index_of_coincidence(noisy) + 0.01