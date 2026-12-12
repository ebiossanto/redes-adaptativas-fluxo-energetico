"""Teorema 3 (Hodge-Morse): espectro do Hessiano no minimizador."""
import pytest


def test_theorem_B(run_otra):
    data = run_otra("B")
    tb = data["theorem_B"]
    assert len([k for k in tb if "gamma" in k.lower()]) >= 4

    # Redes com ciclos: autovalor minimo = gamma-1 (nos ciclos) e gamma+1 (cortes)
    for key in ("neumann_gamma1.5", "neumann_gamma3.0"):
        v = tb[key]
        assert v["eig_min"] == pytest.approx(v["predicted_cycle"], abs=1e-6), key
        assert v["n_eig_cycle"] == v["beta1"] == 4
        assert v["n_eig_cut"] == v["n"] - 1 == 5

    # Losango (beta1=1) e Thevenin: espectro completo contra o previsto
    for key in ("neumann_gamma0.5_diamond", "thevenin_gamma0.7_diamond"):
        v = tb[key]
        assert sorted(v["eig"]) == pytest.approx(sorted(v["predicted"]), abs=1e-6), key
