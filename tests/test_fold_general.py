"""F2-1: dobra em redes gerais (gamma<1, fonte de Thevenin) -- evidencia numerica.

Verifica, em 4 grafos (canal, losango, ponte de Wheatstone, theta com caminho
minimo de 3 arestas):
  * abaixo de 0.995*E_c(L_min) nenhuma condicao inicial (caminho minimo ou
    suporte pleno aleatorio) sobrevive;
  * acima de 1.005*E_c(L_min) a CI do caminho minimo converge ao ramo teorico
    g*(E) (erro relativo < 1e-4) e as arestas fora do caminho sao podadas;
  * E_c(L) = L^((1+gamma)/2) * E_c(1)  (reducao em serie, exata).
"""
import pytest


def test_fold_general(run_otra):
    data = run_otra("foldG")
    fg = data["fold_general"]
    gam = fg["gamma"]
    assert set(fg["graphs"]) == {"canal", "losango", "wheatstone", "theta_L3"}

    ec1 = fg["graphs"]["canal"]["E_c_pred"]
    assert ec1 == pytest.approx(1.7547653506, abs=1e-9)      # caso de canal unico (Teorema 4c)

    for name, v in fg["graphs"].items():
        L = v["L_min"]
        # lei de escala exata da reducao em serie
        assert v["E_c_pred"] == pytest.approx(L ** ((1 + gam) / 2) * ec1, rel=1e-12), name
        # abaixo do limiar: todas as CIs colapsam
        assert v["max_g_below"] < 1e-6, f"{name}: survival below E_c ({v['max_g_below']})"
        # acima: ramo teorico, so no caminho minimo
        assert v["rel_err_g_above"] < 1e-4, f"{name}: {v['rel_err_g_above']}"
        assert v["max_g_off_path_above"] < 1e-6, f"{name}: off-path edges survived"

    # a rede com menor caminho mais longo tem limiar maior (Lmin=3 > Lmin=2 > Lmin=1)
    e = {n: fg["graphs"][n]["E_c_pred"] for n in fg["graphs"]}
    assert e["canal"] < e["losango"] < e["theta_L3"]
    assert e["losango"] == pytest.approx(e["wheatstone"])
