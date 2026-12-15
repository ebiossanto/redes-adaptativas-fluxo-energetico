"""F2-3: acoplamento de Casimir -- estabilidade linear (modelos A e B).

Modelo A (Onsager L = S + A): -(D + Omega*A) grad F -- Fdot <= 0 exato e
estabilidade LINEAR INCONDICIONAL (teorema da secao 3.2 do doc de teoria aberto:
autovalores de (D+Omega A)H = autovalores de S + Omega B com S > 0, B antisim ->
Re > 0). Logo NAO ha bifurcacao de Hopf dentro do framework de Onsager, para
qualquer m e qualquer Omega.

Modelo B: -(I - Omega*J) D grad F -- quebra Fdot <= 0; em m = 2 o sistema e
estavel sse tr(DH) - Omega tr(JDH) > 0 -> HOPF EXATO em
Omega_c = tr(DH)/tr(JDH) (simetria zera tr(JDH) e suprime o Hopf).
"""
import pytest


def test_casimir_hopf(run_otra):
    data = run_otra("hopf")
    ch = data["casimir_hopf"]

    # --- Modelo A: estavel para todo Omega em m = 2 e m = 4 (teorema) ---
    for key in ("A_m2_paralelos", "A_m4_losango"):
        a = ch[key]
        assert a["stable_all_omega"], f"modelo A instavel em {key}: {a['max_re_global']}"
        assert a["max_re_global"] < 0.0, key
        assert min(a["H_eig"]) > 0.0, f"Hessiano nao definido positivo em {key}"

    # --- Modelo B: Hopf exato em Omega_c = tr(DH)/tr(JDH) ---
    b = ch["B_m2_assimetrico"]
    assert b["tr_JDH"] > 0.0, "rede deveria ser assimetrica (k1 != k2)"
    # Omega_c numerico (interpolacao do cruzamento) bate com a formula fechada
    assert b["omega_c_num"] == pytest.approx(b["omega_c_pred"], rel=1e-3)
    # no proprio Omega_c o autovalor toca o eixo imaginario
    assert b["re_at_omega_c"] == pytest.approx(0.0, abs=1e-9)
    # abaixo de Omega_c: estavel; acima: instavel
    assert b["stable_below_omega_c"] and b["unstable_above_omega_c"]
    # a hipotese de assimetria e necessaria: simetria (tr_JDH = 0) nao tem Hopf
    assert abs(b["tr_DH"]) > 0.0

    print("test_casimir_hopf PASSED")
