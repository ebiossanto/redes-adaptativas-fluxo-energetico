"""F2-1: teorema da dobra de rede, E_c(G) = h(K_min) (Dijkstra com pesos k_e^(1/(1+gamma))).

* verificacao dinamica em arestas heterogeneas e grafos aleatorios (via `otra foldH`);
* o caso 'hetero_trap' mostra que o caminho de menos arestas NAO e o otimo;
* estabilidade: Hessiano de F positivo no ramo I>I*, com autovalor negativo em I<I*.
"""
import sys

import numpy as np
import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "codigo"))


def test_fold_network_dynamics(run_otra):
    fn = run_otra("foldH")["fold_network"]
    gam = fn["gamma"]
    for name, v in fn["graphs"].items():
        assert v["max_g_below"] < 1e-6, f"{name}: equilibrio nao nulo abaixo de E_c"
        assert v["rel_err_g_above"] < 1e-4, f"{name}: {v['rel_err_g_above']}"
        assert v["max_g_off_path_above"] < 1e-6, f"{name}: arestas fora do caminho sobreviveram"
        # o limiar do caminho otimo nunca excede o do caminho de menos arestas
        assert v["E_c"] <= v["E_c_hop_path"] + 1e-12, name

    trap = fn["graphs"]["hetero_trap"]
    assert trap["L_path"] == 3 and trap["L_hops_min"] == 2, "caminho otimo deve ter MAIS arestas"
    assert trap["E_c"] == pytest.approx(2.0, abs=1e-9)          # I* = 1/2, K = 3*(1/4)^(2/3)
    assert trap["E_c_hop_path"] > 2.5 * trap["E_c"]

    # ha instancias aleatorias em que o otimo ponderado difere do de menos arestas
    assert any(v["K_min"] < v["K_hop_path"] - 1e-9 for v in fn["graphs"].values())


def test_homogeneous_reduces_to_hop_count():
    import otra_unified as O
    gam, gs = 0.5, 1.0
    for L in (1, 2, 3, 5):
        _, Ec = O.fold_threshold(L, gam, gs)
        assert Ec == pytest.approx(L ** ((1 + gam) / 2) * 1.7547653506, rel=1e-9)
        assert Ec == pytest.approx(O.fold_path_theory(L, gam, 1.0, gs)[1], rel=1e-12)


@pytest.mark.parametrize("kpath", [[1.0, 1.0, 1.0], [0.25, 2.0, 1.0, 0.5]])
def test_path_hessian_stability(kpath):
    """Hessiano numerico de F no caminho: PD no ramo estavel, 1 autovalor < 0 no instavel."""
    import otra_unified as O
    gam, gs = 0.5, 1.0
    L = len(kpath)
    K = sum(k ** (1 / (1 + gam)) for k in kpath)
    _, Ec = O.fold_threshold(K, gam, gs)
    E = 1.3 * Ec
    edges = [(i, i + 1) for i in range(L)]
    net = O.Net(L + 1, edges, 0, L, mode="thevenin", E=E, gs=gs, k=np.array(kpath), gamma=gam)
    for stable in (True, False):
        g = O.path_branch(E, kpath, gam, gs, stable=stable)
        assert np.linalg.norm(net.gradF(g)) < 1e-8          # e de fato um equilibrio
        eig = np.linalg.eigvalsh(O.hessF_numeric(net, g))
        if stable:
            assert eig.min() > 1e-6, eig
        else:
            assert eig.min() < -1e-6 and np.sum(eig < 0) == 1, eig
