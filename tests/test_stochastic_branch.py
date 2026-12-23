"""F2-4 (§4.2): lei estacionária de Gibbs corrigida + Kramers na dobra.

* lei corrigida: pi(g) ∝ g^{-2} e^{-beta Fl(g)} com Fl = ∫ F'/g (a forma
  do doc, g^{-1} e^{-beta F}, NAO satisfaz a Fokker-Planck de §4.1);
* normalizabilidade p/ gamma > 1: drift de u em g->0 vale (E^2-c)/tau -
  sigma^2/2 > 0 ⇔ sigma < sigma_crit = sqrt(2(E^2-c)/tau); para gamma < 1
  o drift diverge para -∞ (extincao em tempo finito persiste com σ > 0);
* Kramers na dobra (E = 1.05 E_c, gamma = 0.5): ln tau e ln t_int lineares
  em 1/sigma^2 com R^2 > 0.99 (via `otra gibbs`).
"""
import sys

import numpy as np
import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "codigo"))


def test_recurrence_and_normalization():
    """Fl' = F'/g; drift de u: recorrente (g>1) vs extincao (g<1) em g->0."""
    import otra_unified as O
    from scipy.optimize import brentq

    # F_log e primitiva de F'/g: derivada numerica bate com F'/g
    E, gs, k, c, tau = 1.0, 1.0, 1.0, 0.0, 1.0
    for gam in (0.5, 2.0):
        for g in (0.05, 0.3, 1.0, 2.5):
            h = 1e-6
            d = (O.F_log(g + h, E, gs, k, gam, c) - O.F_log(g - h, E, gs, k, gam, c)) / (2 * h)
            assert d == pytest.approx(O._Fprime(g, E, gs, k, gam, c) / g, rel=1e-5)

    # gamma > 1: drift de u em g->0 = (E^2-c)/tau - sigma^2/2 (recorrencia
    # p/ sigma < sigma_crit, absorcao p/ sigma > sigma_crit)
    gam = 2.0
    b_far = O.u_drift(-100.0, E, gs, k, gam, c, tau, 0.7)
    assert b_far == pytest.approx((E ** 2 - c) / tau - 0.5 * 0.7 ** 2, rel=1e-6)
    assert b_far > 0.0                                   # recorrente (Gibbs normalizavel)
    sig_crit = np.sqrt(2.0 * (E ** 2 - c) / tau)
    assert O.u_drift(-100.0, E, gs, k, gam, c, tau, 1.5 * sig_crit) < 0.0   # > sigma_crit

    # gamma < 1: kg^{g-1} -> +∞ faz F' -> +∞ e o drift de u -> -∞ — a
    # extincao em tempo finito PERSISTE com sigma > 0 (sem refugio pelo ruido)
    gam = 0.5
    assert O.u_drift(-100.0, E, gs, k, gam, c, tau, 0.3) < -1e3
    # a lei pi(g) ~ g^{-2} e^{-beta Fl} NAO normaliza p/ gamma < 1: Fl -> -∞
    # no 0 (termo k g^{g-1}/(g-1)) faz a massa fugir para u -> -∞
    u = np.linspace(-60.0, 0.0, 4000)
    dxu = float(np.diff(u).mean())
    mass_left = lambda p: float(p[:200].sum() * dxu)     # 5% esquerdo da grade
    p_lo = O.u_pi(u, E, gs, k, 0.5, c, tau, 0.3)
    assert mass_left(p_lo) > 0.99                        # colapsa em u -> -∞
    p_hi = O.u_pi(u, E, gs, k, 2.0, c, tau, 0.7)         # gamma > 1: normalizavel
    assert mass_left(p_hi) < 1e-6                        # decai rapido p/ esquerda

    # barreira da dobra: F'(g) = -tau sigma^2/2 tem raizes sela < min
    gam, E = 0.5, 1.05 * (2.0 / 1.5 * np.sqrt(1.0) * (0.5 / 1.5) ** (-0.25))
    for s in (0.25, 0.40):
        tgt = -tau * s ** 2 / 2.0
        f = lambda g: O._Fprime(g, E, gs, k, gam, c) - tgt
        gl = np.logspace(-4, 1, 3000)
        idx = np.where(np.diff(np.sign([f(g) for g in gl])) != 0)[0]
        assert len(idx) == 2, "dobra deve ter sela e minimo"
        gA = brentq(f, gl[idx[0]], gl[idx[0] + 1])
        gB = brentq(f, gl[idx[-1]], gl[idx[-1] + 1])
        assert gA < gB
        fl = O.F_log(np.array([gA, gB]), E, gs, k, gam, c)
        dW = (fl[0] - fl[1]) / tau + 0.5 * s ** 2 * (np.log(gA) - np.log(gB))
        assert 0.0 < fl[0] - fl[1] < 0.5                 # ΔFl ~ 0.17
        assert dW > 0.0                                  # barreira W = Fl/tau + s^2 u/2 > 0


def test_gibbs_stationary_and_kramers(run_otra):
    """EM vs lei corrigida (KS ~ 50x melhor que a do doc) + Arrhenius Kramers."""
    gb = run_otra("gibbs")["gibbs"]

    # (a) gamma > 1: KS pequeno na lei corrigida, ~dezenas de vezes pior na do doc
    s = gb["stationary"]
    assert s["ks_corrected"] < 0.05, s
    assert s["ks_doc"] > 10.0 * s["ks_corrected"], s
    assert s["drift_u_at_g0"] > 0.0                     # recorrencia p/ sigma=0.7 < sigma_crit
    assert s["sigma_crit"] == pytest.approx(np.sqrt(2.0), rel=1e-12)

    # (b) gamma < 1 na dobra: ln tau e ln t_int lineares em 1/sigma^2
    k = gb["kramers"]
    assert k["gamma"] == 0.5 and k["E"] == pytest.approx(1.05 * k["E_c"], rel=1e-12)
    assert len(k["rows"]) >= 5
    for r in k["rows"]:
        assert r["n_esc"] >= 50, f"sigma={r['sigma']}: poucos escapes ({r['n_esc']})"
        assert r["g_saddle"] < r["g_min"]
        assert r["delta_Fl"] > 0.0 < r["delta_W"]
    assert k["r2_tau"] > 0.99, k["r2_tau"]               # ln tau vs 1/sigma^2
    assert k["r2_kramers"] > 0.99, k["r2_kramers"]       # ln tau vs beta ΔW
    assert k["r2_int"] > 0.99, k["r2_int"]               # ln t_int (sem censura)
    # inclinação: 2 ΔFl/τ² (pred) e 1 no plano beta ΔW — mesma ordem
    assert 0.7 * k["slope_pred_ref"] < k["slope_tau"] < 1.3 * k["slope_pred_ref"]
    assert 0.7 < k["slope_kramers"] < 1.3
    # Arrhenius: tau cresce monotonicamente com 1/sigma^2
    tau = np.array([r["tau_mean"] for r in k["rows"]])
    assert np.all(np.diff(tau) < 0.0)


def test_gibbs_registered():
    """`gibbs`/F2-4 registrados no CLI: docstring do main e alias F2-4."""
    import otra_unified as O
    assert "gibbs" in (O.main.__doc__ or "")
    src = open(O.__file__, encoding="utf-8").read()
    assert '"F2-4": "gibbs"' in src
    assert "gibbs=test_gibbs" in src
