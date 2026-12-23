"""§1.3 do doc de teoria (F2-1): tres extensoes do teorema da dobra.

* (a) gamma_e/c_e HETEROGENEOS POR ARESTA (§1.4): lei por aresta, funcional de
  caminho E_P(I) com E'' > 0, E_c(G) = min_P E_c(P); abaixo de 0.99 E_c tudo
  extingue, acima o estado converge ao ramo I+ (rel < 1e-4), exatamente um
  autovalor negativo em I- e singularidade na dobra (nao degenerada);
* (b) NEUMANN (corrente imposta) E GAMMA >= 1 (§1.5): cadeia com equilibrio
  estavel para TODO I (sem dobra), losango Neumann com sela interior + faces
  estaveis, Thevenin gamma >= 1 sem dobra (limiar fechado, unico equilibrio
  estavel acima, extincao abaixo);
* (c) BACIAS DE ATRACAO (§1.6): grade 12x12 em hetero_trap com E = 1.15 E_c —
  exatamente dois atraidores, F monotone na trajetoria toda, pares de CI com
  o MESMO F(0) em bacias DIFERENTES, sela I- separa +/-eps. Figura: fig8_basins.
"""
import sys

import numpy as np
import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "codigo"))


def test_hetero_helpers_consistency():
    """Helpers heterogeneos: caso uniforme reduz ao F2-1 (foldC) bit a bit."""
    import otra_unified as O
    kpath = np.array([4.0, 0.25, 1.0])
    gam, gs, c = 0.5, 1.0, 0.25
    Is_u, Ec_u = O.fold_cost_threshold(kpath, gam, gs, c)
    Is_h, Ec_h = O.fold_het_threshold(kpath, np.full(3, gam), np.full(3, c), gs)
    assert Is_h == pytest.approx(Is_u, rel=1e-10)
    assert Ec_h == pytest.approx(Ec_u, rel=1e-10)
    Eup = 1.1 * Ec_u
    Im_u, Ip_u = O.fold_cost_branches(Eup, kpath, gam, gs, c)
    Im_h, Ip_h = O.fold_het_branches(Eup, kpath, np.full(3, gam), np.full(3, c), gs)
    assert (Im_h, Ip_h) == pytest.approx((Im_u, Ip_u), rel=1e-9)
    # E'(I*) = 0 e E'' = sum Phi'' > 0 no minimo heterogeneo
    dE = lambda x: O.E_path_dE_het(x, kpath, np.full(3, gam), np.full(3, c), gs)
    assert abs(dE(Is_h)) < 1e-8
    h = 1e-5 * Is_h
    E = lambda x: O.E_path_het(x, kpath, np.full(3, gam), np.full(3, c), gs)
    assert (E(Is_h + h) - 2 * Ec_h + E(Is_h - h)) / h ** 2 > 0.0
    # gamma_e >= 1: SEM dobra — limiar fechado sum sqrt(c+k) (γ=1) / sum sqrt(c)
    g1 = O.fold_het_threshold(kpath, np.ones(3), np.full(3, c), gs)
    assert g1 == (0.0, pytest.approx(float(np.sum(np.sqrt(c + kpath))), rel=1e-12))
    g2 = O.fold_het_threshold(kpath, np.full(3, 2.0), np.full(3, c), gs)
    assert g2 == (0.0, pytest.approx(float(np.sum(np.sqrt(np.full(3, c)))), rel=1e-12))
    # misto gamma<1/gamma>=1 fora do escopo verificado
    with pytest.raises(ValueError):
        O.fold_het_threshold(kpath, np.array([0.5, 0.5, 1.5]), np.full(3, c), gs)


def test_sec13_hetero_neumann_basins(run_otra):
    """Bloco (a)+(b)+(c) via `otra sec13` (3 grafos heterogeneos + Neumann + bacias)."""
    s = run_otra("sec13")["sec13"]

    # ---- (a) heterogeneos por aresta ----
    het = s["hetero"]
    assert het["summary"]["n_graphs"] >= 3, "§1.4 exige >= 3 grafos heterogeneos"
    assert het["summary"]["max_rel_err_g_plus"] < 1e-4
    assert het["summary"]["max_g_below"] < 1e-6          # abaixo de 0.99 E_c: tudo extingue
    assert het["summary"]["n_saddle_neg"] == het["summary"]["n_graphs"]
    assert het["summary"]["max_edge_law_res"] < 1e-10    # (dphi^2-c_e) phi^(g_e-1) = k_e i^(g_e-1)
    assert het["summary"]["max_off_path_g"] < 1e-6       # poda fora do caminho otimo
    for name, v in het["graphs"].items():
        assert len(v["gamma_e"]) == v["m"] and len(v["c_e"]) == v["m"], name
        assert v["E_c"] > 0.0 and v["I_star"] > 0.0, name
        assert v["I_minus"] < v["I_star"] < v["I_plus"], name
        assert v["eig_plus_min"] > 1e-6, f"{name}: ramo I+ instavel"
        assert v["eig_minus_n_neg"] == 1, f"{name}: I- deveria ser sela 1D"
        assert v["fold_min_abs_eig"] < 1e-4, f"{name}: dobra nao singular"
        assert v["fold_grad_inf"] < 1e-8, name
        assert v["n_above"] >= 1, name
    # heterogeneidade de verdade: os E_c(P) diferem entre si em cada grafo
    for name, v in het["graphs"].items():
        ecs = list(v["e_c_p"].values())
        assert max(ecs) > min(ecs) * (1 + 1e-6), f"{name}: caminhos identicos"

    # ---- (b) Neumann (corrente imposta) e gamma >= 1 ----
    neu = s["neumann"]
    ch = neu["chain_gamma_lt1"]
    assert ch["n_I"] >= 5                                   # equilibrio para TODO I testado
    assert ch["max_rel_err"] < 1e-4                         # g_e = I/Phi_e(I) exato
    assert ch["min_eig"] > 0.0                              # estavel (sem dobra)
    dia = neu["diamond_gamma_lt1"]
    assert dia["n_neg_interior"] == 1                       # interior simetrico e SELA
    assert dia["eig_interior"][0] < -1e-6
    assert dia["max_rel_err_face"] < 1e-4                   # faces: ramo teorico
    assert dia["eig_face_min"] > 1e-6                       # faces estaveis (bistabilidade)
    for gk, v in neu["thevenin_gamma_ge1"].items():
        assert v["rel_err_g_plus"] < 1e-4, gk              # unico equilibrio acima de E_c
        assert v["eig_min"] > 1e-6, gk
        assert v["g_max_below"] < 1e-6, gk                 # abaixo do limiar: extincao
        if v["I_cf_rel_err"] is not None:                  # γ=1: I_c fechado
            assert v["I_cf_rel_err"] < 1e-9, gk

    # ---- (c) bacias de atração ----
    b = s["basins"]
    assert b["E_over_Ec"] == pytest.approx(1.15, rel=1e-12)
    assert b["n_grid"] == 144
    assert b["n_labels"]["?"] == 0, "somente 2 atraidores na grade"
    assert b["n_labels"]["."] > 0 and b["n_labels"]["B"] > 0  # ambos presentes
    assert b["max_rel_err_final_B"] < 1e-4                 # finais B = ramo teorico I+
    assert b["max_dF_trajectory"] < 1e-9                  # F monotone (Lyapunov)
    # F(0) NAO particiona as bacias: par com mesmo F(0) em bacias diferentes
    assert b["same_F0_diff_basin_abs"] > 0.0
    assert b["same_F0_over_range"] < 1e-3                 # mesma F(0) num intervalo minusculo
    # sela I- separa: +eps -> I+, -eps -> extincao
    assert b["saddle_split"] == ["B", "ext"]
    assert b["saddle_eig"][0] < -1e-6
    assert b["fold_min_abs_eig"] < 1e-4                   # singularidade na dobra
