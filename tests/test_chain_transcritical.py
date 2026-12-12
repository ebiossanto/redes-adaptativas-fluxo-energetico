"""Transcritica exata numa cadeia (Dirichlet + custo linear), V_c = N*sqrt(c)."""
import math

import pytest


def test_chain_transcritical(run_otra):
    data = run_otra("chain")
    assert "chain_transcritical" in data, "chain_transcritical missing"
    for n in (1, 2, 3, 4):
        row = data["chain_transcritical"][str(n)]
        assert row["Vc"] == pytest.approx(n * math.sqrt(0.25), abs=1e-12)
        assert isinstance(row["max_abs_err"], float)
        assert row["max_abs_err"] < 5e-4, f"N={n}: {row['max_abs_err']}"
