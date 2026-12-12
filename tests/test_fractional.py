"""Memoria fracionaria de Caputo (Prop. 6): relaxacao em lei de potencia."""
import pytest


def test_fractional(run_otra):
    data = run_otra("frac")
    assert "fractional" in data, "fractional missing from results.json"
    frac = data["fractional"]

    for a in ["1.0", "0.9", "0.7", "0.5"]:
        assert a in frac, f"alpha={a} missing"
        assert "F_monotone" in frac[a], f"F_monotone missing for alpha={a}"

    # Com h=0.2: F monotona para alpha >= 0.7; para alpha=0.5 o esquema L1
    # produz um aumento transitorio (limitacao documentada no artigo; com
    # h <= 0.1 a monotonia e recuperada -- docs/relatorio-reproducao.md §3.9).
    for a in ["1.0", "0.9", "0.7"]:
        assert frac[a]["F_monotone"] is True, f"F should be monotone for alpha={a}"
    assert frac["0.5"]["F_monotone"] is False

    # Inclinacao log-log tardia ~ -alpha (artigo: -0.915 / -0.712 / -0.495)
    for a, expected in [("0.9", -0.915), ("0.7", -0.712), ("0.5", -0.495)]:
        assert frac[a]["late_slope"] == pytest.approx(expected, abs=5e-3), (
            f"late_slope for alpha={a}: {frac[a]['late_slope']}"
        )
    assert frac["1.0"]["late_slope"] is None
