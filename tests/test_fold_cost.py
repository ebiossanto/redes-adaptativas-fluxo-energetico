"""F2-1 com custo linear c > 0: a dobra persiste (prova em docs/teoria §1.2).

* lei de aresta (dphi^2 - c) dphi^(gamma-1) = k i^(gamma-1): residuo, Phi'
  fechada vs diferencas finitas, convexidade (E'' > 0), Phi >= sqrt(c), c -> 0;
* funcional de caminho E(I) = I/gs + sum Phi_e(I): unico minimo, dois ramos
  I- < I* < I+ com E(I+-) = E, E_c(c) > E_c(0) e E_c(c -> 0) -> E_c(0);
* em >= 3 grafos (via `otra foldC`): abaixo de 0.99 E_c nada sobrevive, acima
  de 1.02 E_c o caminho otimo converge ao ramo teorico (rel < 1e-4) e as
  demais arestas sao podadas; hessiano restrito ao caminho: PD em I+, exatamente
  um autovalor negativo em I-, singular no dobramento (nao degenerada).
"""
import sys

import numpy as np
import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "codigo"))


def test_edge_law_with_cost():
    """Lei de aresta com c > 0: exata, decrescente, convexa, Phi >= sqrt(c), c -> 0."""
    import otra_unified as O
    gam, c = 0.5, 0.25
    for k in (0.25, 1.0, 4.0):
        for i in np.logspace(-3, 3, 9):
            p = O.phi_edge(i, k, gam, c)
            g = i / p
            # residual da lei de equilibrio dphi^2 = c + k g^(gamma-1)
            assert abs(p * p - c - k * g ** (gam - 1.0)) < 1e-10, (k, i)
            assert p > np.sqrt(c), (k, i)                     # piso dphi >= sqrt(c)
            assert O.phi_edge_deriv(i, k, gam, c) < 0.0       # resistencia diferencial negativa
            # limite c -> 0: potencia pura dphi = k^a i^(-b)
            p0 = O.phi_edge(i, k, gam, 0.0)
            assert O.phi_edge(i, k, gam, 1e-9) == pytest.approx(p0, rel=1e-6)
            assert p > p0                                     # custo linear AUMENTA a queda
            # convexidade de Phi (segunda diferenca central > 0)
            h = 1e-5 * i
            sec = (O.phi_edge(i + h, k, gam, c) - 2 * p + O.phi_edge(i - h, k, gam, c)) / h ** 2
            assert sec > 0.0, (k, i, sec)


def test_path_functional_fold_cost():
    """E(I) estritamente convexa com unico minimo I*: dois ramos para E > E_c."""
    import otra_unified as O
    gam, gs, c = 0.5, 1.0, 0.25
    kpath = np.array([4.0, 0.25, 1.0])
    Is, Ec = O.fold_cost_threshold(kpath, gam, gs, c)
    E = lambda x: O.E_path(x, kpath, gam, gs, c)
    dE = lambda x: O.E_path_dE(x, kpath, gam, gs, c)

    assert abs(dE(Is)) < 1e-8                                # E'(I*) = 0
    h = 1e-4 * Is
    assert (E(Is + h) - 2 * Ec + E(Is - h)) / h ** 2 > 0.0    # E'' > 0 (convexa)

    # dois ramos para E > E_c: I- < I* < I+ com E(I+-) = E e E'(I-) < 0 < E'(I+)
    Eup = 1.1 * Ec
    Im, Ip = O.fold_cost_branches(Eup, kpath, gam, gs, c)
    assert Im < Is < Ip
    assert E(Im) == pytest.approx(Eup, rel=1e-9)
    assert E(Ip) == pytest.approx(Eup, rel=1e-9)
    assert dE(Im) < 0.0 < dE(Ip)

    # Phi' fechada de E_path vs diferencas finitas (longe de E' = 0)
    If = 0.5 * Is
    fd = (E(If + h) - E(If - h)) / (2 * h)
    assert dE(If) == pytest.approx(fd, rel=1e-5)

    # monotonia no custo: E_c(c) > E_c(0) e continuidade c -> 0+
    Ec0 = O.fold_threshold(sum(float(k) ** (1 / (1 + gam)) for k in kpath), gam, gs)[1]
    assert Ec > Ec0
    Ec1 = O.fold_cost_threshold(kpath, gam, gs, 1e-9)[1]
    assert abs(Ec1 - Ec0) / Ec0 < 1e-6


def test_fold_cost_network(run_otra):
    """E_c(G) = min_P min_I E_P(I) em >= 3 grafos: dinamica + hessiano + dobramento."""
    fc = run_otra("foldC")["fold_cost"]
    e = fc["edge_law"]
    assert e["max_residual"] < 1e-10
    assert e["min_phi_over_sqrt_c"] > 1.0
    assert e["max_dPhi_closed"] < 0.0
    assert e["max_relerr_dPhi_vs_fd"] < 1e-5
    assert e["min_second_diff"] > 0.0
    assert e["max_relerr_c1e9_to_c0"] < 1e-6
    assert e["min_phi_c_minus_c0"] > 0.0

    assert len(fc["graphs"]) >= 3, "F2-1 c>0 exige >= 3 grafos"
    for name, v in fc["graphs"].items():
        # dinamica: abaixo de 0.99 E_c nada sobrevive; acima, o caminho otimo
        # converge ao ramo teorico I+ com as demais arestas podadas
        assert v["max_g_below"] < 1e-6, f"{name}: equilibrio nao nulo abaixo de E_c"
        assert v["rel_err_g_above"] < 1e-4, f"{name}: {v['rel_err_g_above']}"
        assert v["max_g_off_path_above"] < 1e-6, f"{name}: aresta fora do caminho sobreviveu"
        # custo linear aumenta o limiar; c -> 0+ recupera o caso de potencia pura
        assert v["E_c"] > v["E_c_c0"] + 1e-9, name
        assert abs(v["E_c_c_1e9"] - v["E_c_c0"]) / v["E_c_c0"] < 1e-6, name
        # dobramento: E'(I*) = 0, dois ramos, hessiano singular
        assert v["dE_star"] < 1e-8, name
        assert v["I_minus"] < v["I_star"] < v["I_plus"], name
        assert v["fold_grad_inf"] < 1e-8, name               # g* e equilibrio de fato
        assert v["fold_min_abs_eig"] < 1e-4, name            # autovalor nulo no dobramento
        # estabilidade: PD em I+ e exatamente um autovalor negativo em I-
        assert v["eig_plus_min"] > 1e-6, f"{name}: ramo I+ instavel"
        assert v["eig_minus_n_neg"] == 1 and v["eig_minus_min"] < -1e-6, name
