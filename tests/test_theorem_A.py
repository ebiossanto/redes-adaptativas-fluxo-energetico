"""Teorema A (Lyapunov / convergencia condicional): F nunca aumenta e o fluxo
se aproxima do minimizador nos tres modos de fonte."""


def test_theorem_A(run_otra):
    data = run_otra("A")
    assert "theorem_A" in data, "theorem_A missing from results.json"
    assert set(data["theorem_A"]) >= {"neumann", "dirichlet", "thevenin"}

    for mode, vals in data["theorem_A"].items():
        assert vals["max_dF_dt_positive"] == 0.0, (
            f"F increased for mode {mode}: {vals['max_dF_dt_positive']}"
        )
        # Residuo na janela finita T=60 (ver docs/relatorio-reproducao.md §3.1)
        assert vals["max_dist_to_minimizer"] < 0.05, (
            f"flow far from minimizer for {mode}: {vals['max_dist_to_minimizer']}"
        )
        # Teorema 2 (regra do meio) no mesmo equilibrio: P_diss = k*sum(g^2)
        assert abs(vals["P_diss"] - vals["k_sum_g2"]) < 1e-6, (
            f"P_diss != k*sum(g^2) for mode {mode}"
        )
