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

    # --- Prop. 2.2 (F2-2): monotonia local de F no fluxo linearizado ---
    # F - F* = 1/2 sum_i c_i^2 (v_i^T H v_i) E_alpha(-l_i t^alpha)^2: soma de
    # termos positivos e nao crescentes (Pollard) -> F nao crescente; assintota
    # F - F* ~ C t^(-2 alpha). Ver docs/teoria-aberto-desenvolvimento-continuidade.md §2.2.
    p = frac["prop22"]
    # lemma: autovetores de M H com autovalores distintos sao H-ortogonais
    assert p["lemma_cross_err"] < 1e-10, f"lemma de ortogonalidade: {p['lemma_cross_err']}"
    # base H-ortonormal (GS intra-bloco degenerado)
    assert p["basis_err"] < 1e-10, f"base H-ortonormal: {p['basis_err']}"
    assert p["n_modes"] >= 2 and min(p["lambdas"]) > 0.0, "autovalores de M H reais positivos"
    for a in ("1.0", "0.9", "0.7", "0.5"):
        d = p["alphas"][a]
        assert d["F_modal_monotone"], (
            f"F modal deve ser nao crescente (alpha={a}): max_dF={d['max_dF_modal']}"
        )
        # lemma de Pollard: E_alpha(-x) > 0 e decrescente em [0, inf)
        assert d["E_alpha_monotone"] and d["E_alpha_min"] > 0.0, f"E_alpha (alpha={a})"
        # a formula modal coincide com a forma quadratica direta (base H-ortonormal)
        assert d["modal_vs_direct_err"] < 1e-10, f"modal vs direto (alpha={a})"
        if a != "1.0":
            # regime tardio: F - F* ~ C t^(-2 alpha)
            assert d["modal_late_slope"] == pytest.approx(-2.0 * float(a), abs=8e-2), (
                f"modal_late_slope alpha={a}: {d['modal_late_slope']}"
            )
