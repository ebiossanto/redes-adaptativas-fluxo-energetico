"""Dobra (saddle-node) para gamma<1 com fonte de Thevenin (Teorema 4c)."""
import pytest


def test_fold(run_otra):
    data = run_otra("fold")
    assert "fold" in data, "fold missing from results.json"
    fold = data["fold"]

    # gamma=0.5, k=1, gs=1  ->  g_c = 1/3 ; E_c = 1.7548 (artigo, 4 casas)
    assert fold["g_c"] == pytest.approx(1 / 3, abs=1e-9)
    assert fold["E_c"] == pytest.approx(1.7548, abs=1e-4)

    # Estrutura da bifurcacao: abaixo de E_c o canal e podado; acima, existe
    # um ramo nao-nulo e a condicao inicial pequena ainda colapsa (histerese).
    final = fold["final_g_by_E_and_g0"]
    below, mid, above = sorted(final, key=float)
    assert all(v < 1e-9 for v in final[below].values()), "E<E_c should collapse"
    assert final[mid]["0.02"] < 1e-9 and final[mid]["3.0"] > 0.1, (
        "bistability expected between E_c and the upper threshold"
    )
    assert all(v > 0.5 for k, v in final[above].items() if float(k) >= 0.2)
