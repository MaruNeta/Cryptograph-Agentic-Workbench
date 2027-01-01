from caw.tools.rsa import common_modulus_attack, rsa_audit, wiener_attack


def test_rsa_small_modulus_audit_recovers_key_and_decrypts():
    result = rsa_audit(3233, 17, 2790)
    assert result["break_found"] is True
    assert result["verified"] is True
    assert result["factors"] == [53, 61]
    assert result["private_exponent"] == 2753
    assert result["decrypted"] == 65


def test_wiener_attack_recovers_small_private_exponent():
    n = 10633823966279327363694553002502260713
    e = 519152362400635838977694154394234423
    c = 9898255327945772888047756534393592297
    result = rsa_audit(n, e, c, max_iterations=300)
    assert result["attack"] == "wiener"
    assert result["private_exponent"] == 1000003
    assert result["decrypted"] == 123456789
    assert result["verified"] is True


def test_wiener_attack_function_returns_same_factors():
    n = 10633823966279327363694553002502260713
    e = 519152362400635838977694154394234423
    recovered = wiener_attack(e, n)
    assert recovered["ok"] is True
    assert recovered["d"] == 1000003
    assert recovered["p"] * recovered["q"] == n


def test_common_modulus_attack_recovers_message():
    # Signature is (c1, c2, e1, e2, n); 3233/17/5/2183/1634 -> 1234.
    message = common_modulus_attack(2183, 1634, 17, 5, 3233)
    assert message["ok"] is True
    assert message["m"] == 1234
    assert message["verified"] is True