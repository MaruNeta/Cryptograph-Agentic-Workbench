from caw.tools.registry import run_tool


def test_synthetic_single_bit_leakage_is_detected():
    result = run_tool(
        "run_side_channel_leakage_test",
        {"key_bits": "101101", "n_traces": 600, "noise": 0.25},
    )
    assert result["ok"] is True
    data = result["data"]
    assert data["leakage_detected"] is True
    assert data["max_correlation"] > 0.1
    assert data["leakage_bits"]