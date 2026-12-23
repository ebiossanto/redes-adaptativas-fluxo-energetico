"""
OTRA unificado: redes adaptativas por fluxo de energia (Onsager-Prigogine-Odum)

Pacote de reproducao numerica do artigo:
"Redes Adaptativas por Fluxo de Energia: um modelo unificado Onsager-Prigogine-Odum,
com teoremas de Lyapunov, indice de Morse de Hodge e bifurcacoes exatas"

Lei de adaptacao (unica):
    tau * dg_e/dt = g_e * ( dphi_e^2 - c - k * g_e^(gamma-1) )
Fonte de Thevenin (E, gs):  gs = inf -> Dirichlet (potencial fixo)
                            gs -> 0 com I = gs*E fixo -> Neumann (corrente fixa)
Funcional de Lyapunov:
    F(g) = -J(g) + c*sum(g) + (k/gamma)*sum(g^gamma),
    J = min_phi [ sum g dphi^2 + gs (E - dphi_st)^2 ]

NOMENCLATURA (codigo x artigo): o artigo numera os enunciados 1..4 e as
Proposicoes 5..6; o codigo usa chaves curtas. Mapeamento oficial:
    A        = Teorema 1          T2 / T2G = Teorema 2
    B        = Teorema 3          C        = Teorema 4
    pitch    = Teorema 4(a)       fold     = Teorema 4(c)
    chain    = Teorema 4(d)       frac     = Proposicao 6
Atencao: a chave "C" do codigo e o **Teorema 4** do artigo (pontos criticos),
nao o Teorema 3 — este e a chave "B".
Aliases de CLI aceitos (numeracao do artigo): T1->A, 2->T2, 2G->T2G,
T3->B, T4->C, T4A->pitch, T4C->fold, T4D->chain, P6->frac.

Testes implementados (Teoremas 1-4, Proposicao 6):
  A   Teorema 1 (Lyapunov / convergencia condicional)    -> fig1_lyapunov.png
  T2  Teorema 2, caso c=0 gamma=2 (regua do meio D=2M)  -> (sem fig)
  T2G Teorema 2, identidade geral D = gamma*C + (1-gamma)*c*Sigma g
      (casos c>0 e/ou gamma!=2; verifica que D = 2C FALHA fora de c=0, gamma=2)
  B   Teorema 3 (Hodge-Morse / espectro do Hessiano)    -> (sem fig)
  pitch  Teorema 4(a) (pitchfork em gamma=1)            -> fig2_pitchfork.png
  chain  Teorema 4(d) (transcritica em cadeia)          -> fig3_chain.png
  fold   Teorema 4(c) (dobra exata / biestabilidade)    -> fig4_fold.png
  C   Teorema 4 (pontos criticos: dobra 4(c) e transc. 4(d), com os
      limiares fechados E_c e V_c verificados numericamente)
  frac   Proposicao 6 (memoria fracionaria de Caputo)   -> fig5_fractional.png

Uso:
    python otra_unified.py                 # roda todos os testes (A, T2, T2G, B, pitch, chain, fold, foldG, C, frac)
    python otra_unified.py A B fold        # roda somente os testes indicados
    python otra_unified.py T1 T4C P6       # idem, usando a numeracao do artigo

Dependencias: numpy, scipy, matplotlib.
Saida:  papers/01-paper-principal/figuras/fig*.png/svg/pdf  (figuras)
        codigo/results.json                        (numeros consolidados citados no artigo)
        Defina OTRA_OUTDIR=<dir> para gravar results.json e figuras/ em outro lugar.
"""

import sys
import json
import os
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize, fsolve, brentq
from scipy.special import erfcx, gammaln
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": .25, "figure.dpi": 130})

# Caminhos de saida (results.json + figuras). Ordem de prioridade:
#   1. variavel de ambiente OTRA_OUTDIR  -> <OTRA_OUTDIR>/results.json e /figuras
#      (usada pela suite pytest para nao sujar arquivos versionados);
#   2. layout do repositorio (este script fica em codigo/) -> caminhos do artigo;
#   3. pacote instalado fora do repositorio (nao editavel) -> ./otra_output do
#      diretorio corrente, nunca dentro do site-packages.
ROOT = Path(__file__).resolve().parent.parent
if os.environ.get("OTRA_OUTDIR"):
    _OUT = Path(os.environ["OTRA_OUTDIR"]).expanduser().resolve()
    FIGDIR = _OUT / "figuras"
    RESFILE = _OUT / "results.json"
elif (ROOT / "papers" / "01-paper-principal").is_dir():
    FIGDIR = ROOT / "papers" / "01-paper-principal" / "figuras"
    RESFILE = ROOT / "codigo" / "results.json"
else:
    _OUT = Path.cwd() / "otra_output"
    FIGDIR = _OUT / "figuras"
    RESFILE = _OUT / "results.json"
FIGDIR.mkdir(parents=True, exist_ok=True)

FIG = str(FIGDIR) + "/"

# Resultados acumulados: carrega o que ja existe para que uma execucao parcial
# (ex.: python otra_unified.py T2 durante os testes) nao apague as demais chaves
# mantendo results.json coerente (requisito P0 da revisao do Teorema 2).
RES = {}
if RESFILE.exists():
    try:
        with open(RESFILE, "r", encoding="utf-8") as f:
            RES = json.load(f)
    except (json.JSONDecodeError, OSError):
        RES = {}

# ----------------------------------------------------------------- rede
def _solve_psd(A, b):
    """Resolve A x = b; se A for singular, devolve a solucao de norma minima.

    A poda de arestas (extincao em tempo finito para gamma < 1) pode isolar
    nos e tornar o Laplaciano reduzido singular; `solve` lancaria LinAlgError
    nesse caso. `lstsq` (SVD) devolve a solucao de norma minima -- phi = 0 no
    componente isolado -- sem excecao, mantendo a integracao em andamento.
    """
    try:
        return np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        return np.linalg.lstsq(A, b, rcond=1e-12)[0]


class Net:
    def __init__(self, n, edges, s, t, mode="neumann", E=1.0, gs=1.0, I=1.0, k=1.0, gamma=2.0, c=0.0):
        self.n, self.edges, self.s, self.t = n, edges, s, t
        self.m = len(edges)
        B = np.zeros((n, self.m))
        for e, (i, j) in enumerate(edges):
            B[i, e], B[j, e] = 1, -1
        self.B = B
        self.mode, self.E, self.gs, self.I = mode, E, gs, I
        # k, gamma e c podem ser escalares (comportamento original, bit a bit) ou
        # vetores por aresta (F2-1: heterogeneos; sec. 1.4 do doc de teoria: gamma_e/c_e)
        self.k = float(k) if np.ndim(k) == 0 else np.asarray(k, float)
        self.gamma = gamma if np.ndim(gamma) == 0 else np.asarray(gamma, float)
        self.c = c if np.ndim(c) == 0 else np.asarray(c, float)
        for _nm, _v in (("k", self.k), ("gamma", self.gamma), ("c", self.c)):
            if np.ndim(_v) and len(_v) != self.m:
                raise ValueError(f"{_nm} vetorial deve ter uma entrada por aresta")
        if np.ndim(self.gamma) and not (np.all(self.gamma < 1) or np.all(self.gamma >= 1)):
            raise ValueError("gamma vetorial exige todos < 1 ou todos >= 1 (run usa uma transformacao por regime)")

    def potentials(self, g):
        """devolve phi (n,), com phi_t = 0

        Usa `_solve_psd`: em grafos saudaveis resolve por `solve` (bit a bit
        identico ao anterior); se a poda desconectar o grafo, cai no `lstsq`
        de norma minima em vez de lancar LinAlgError.
        """
        n, s, t, B = self.n, self.s, self.t, self.B
        L = B @ np.diag(g) @ B.T
        keep = [v for v in range(n) if v != t]
        Lr = L[np.ix_(keep, keep)].copy()
        rhs = np.zeros(n - 1)
        si = keep.index(s)
        if self.mode == "neumann":
            rhs[si] = self.I
        elif self.mode == "dirichlet":
            # elimina no s: phi_s = E
            idx = [i for i in range(n - 1) if i != si]
            phi_r = np.zeros(n - 1)
            phi_r[si] = self.E
            if idx:
                rhs_i = -Lr[np.ix_(idx, [si])][:, 0] * self.E
                phi_r[idx] = _solve_psd(Lr[np.ix_(idx, idx)], rhs_i)
            phi = np.zeros(n)
            phi[keep] = phi_r
            return phi
        else:  # thevenin
            Lr[si, si] += self.gs
            rhs[si] = self.gs * self.E
        phi_r = _solve_psd(Lr, rhs)
        phi = np.zeros(n)
        phi[keep] = phi_r
        return phi

    def dphi(self, g):
        return self.B.T @ self.potentials(g)

    def J(self, g):
        """co-conteudo: dissipacao (Dirichlet/Thevenin) ou -P_N (Neumann)"""
        phi = self.potentials(g)
        d = self.B.T @ phi
        dst = phi[self.s] - phi[self.t]
        if self.mode == "neumann":
            return -self.I * dst            # = -P_N
        if self.mode == "dirichlet":
            return float(np.sum(g * d ** 2))
        return float(np.sum(g * d ** 2) + self.gs * (self.E - dst) ** 2)

    def F(self, g):
        g = np.maximum(g, 0)
        kg = (self.k / self.gamma * np.sum(g ** self.gamma) if np.ndim(self.k) == 0
              and np.ndim(self.gamma) == 0 else float(np.sum(self.k / self.gamma * g ** self.gamma)))
        cc = self.c * g.sum() if np.ndim(self.c) == 0 else float(np.sum(self.c * g))
        return -self.J(g) + cc + kg

    def gradF(self, g):
        return -self.dphi(g) ** 2 + self.c + self.k * np.maximum(g, 1e-300) ** (self.gamma - 1)

    def rhs_logg(self, tau=1.0):
        def f(_, u):
            g = np.exp(u)
            return (self.dphi(g) ** 2 - self.c - self.k * g ** (self.gamma - 1)) / tau
        return f

    def run(self, g0, T, tau=1.0, npts=400, tt=None, gmin=1e-9, return_F=False):
        """Integra em u=log g. Para gamma<1 as arestas extinguem em tempo finito: evento terminal
        quando g_e < gmin; a aresta e declarada extinta (g=0) e a integracao continua na subrede.
        gamma pode ser escalar ou vetor por aresta (todos < 1 ou todos >= 1; sec. 1.4).

        Com return_F=True devolve tambem o funcional ao longo da trajetoria:
        (t, G, F) em vez de (t, G); por padrao a assinatura antiga e preservada."""
        tt = np.linspace(0, T, npts) if tt is None else np.asarray(tt)
        alive = np.ones(self.m, bool)
        gam = self.gamma
        ge1 = bool(np.all(np.asarray(gam) >= 1))
        u = np.log(np.asarray(g0, float)) if ge1 else np.asarray(g0, float) ** (1 - gam)
        t0 = 0.0
        Tt, Gg = [], []
        while True:
            idx = np.where(alive)[0]
            g_e = gam if np.ndim(gam) == 0 else gam[idx]
            c_e = self.c if np.ndim(self.c) == 0 else self.c[idx]
            k_e = self.k if np.ndim(self.k) == 0 else self.k[idx]
            if ge1:
                def f(_, w, idx=idx, g_e=g_e, c_e=c_e, k_e=k_e):
                    g = np.zeros(self.m); g[idx] = np.exp(w)
                    d = self.dphi(g)[idx]
                    return (d ** 2 - c_e - k_e * np.exp(w * (g_e - 1))) / tau
                ev = lambda _, w: np.min(w) - np.log(gmin)
                to_g, meth, thr = np.exp, "LSODA", np.log(gmin)
            else:   # gamma<1: x = g^(1-gamma) regulariza a extincao em tempo finito (x_dot = (1-gamma)(x(dphi^2-c)-k))
                p = 1.0 / (1.0 - g_e)
                om = 1.0 - g_e
                def f(_, w, idx=idx, p=p, om=om, c_e=c_e, k_e=k_e):
                    xi = np.maximum(w, 0.0)
                    g = np.zeros(self.m); g[idx] = xi ** p
                    d = self.dphi(g)[idx]
                    return om * (xi * (d ** 2 - c_e) - k_e) / tau
                ev = lambda _, w: np.min(w) - 1e-9
                to_g, meth, thr = (lambda w, p=p: np.maximum(w, 0.0) ** p), "RK45", 1e-9
            # evento terminal apenas quando ha extincao de arestas (gamma<1);
            # para gamma>=1 nao ha extincao, entao nao e terminal (evita brentq
            # sem mudanca de sinal em versoes recentes do scipy)
            ev.terminal = not ge1
            tsel = tt[tt >= t0]
            sol = solve_ivp(f, (t0, tt[-1]), u[idx], t_eval=tsel, method=meth, rtol=1e-9, atol=1e-12, events=ev)
            for j in range(len(sol.t)):
                g = np.zeros(self.m); g[idx] = to_g(sol.y[:, j]); Tt.append(sol.t[j]); Gg.append(g)
            if sol.status != 1:
                break
            wlast = sol.y_events[0][-1]; tev = sol.t_events[0][-1]
            alive[idx[wlast <= thr * (1 + 1e-3) + 1e-12]] = False
            gev = np.zeros(self.m); gev[idx] = to_g(wlast); gev[~alive] = 0.0
            Tt.append(float(tev)); Gg.append(gev)
            if not alive.any():
                break
            t0 = float(tev)
            u = np.full(self.m, -1e3 if ge1 else 0.0); u[idx] = wlast
        Tt, Gg = np.array(Tt), np.array(Gg).T
        if Tt[-1] < tt[-1] - 1e-9:
            extra = tt[tt > Tt[-1]]
            Tt = np.concatenate([Tt, extra]); Gg = np.hstack([Gg, np.tile(Gg[:, [-1]], (1, len(extra)))])
        if return_F:
            return Tt, Gg, np.array([self.F(Gg[:, j]) for j in range(Gg.shape[1])])
        return Tt, Gg

    def minimizer(self, g0):
        r = minimize(self.F, g0, jac=self.gradF, method="L-BFGS-B", bounds=[(0, None)] * self.m,
                     options=dict(ftol=1e-15, gtol=1e-12, maxiter=5000))
        return r.x


def Reff(net, g):
    L = net.B @ np.diag(g) @ net.B.T
    u = np.zeros(net.n); u[net.s], u[net.t] = 1, -1
    return float(u @ np.linalg.pinv(L) @ u)


def rand_graph(n, m, seed):
    rng = np.random.default_rng(seed)
    edges = [(i, i + 1) for i in range(n - 1)]                      # espinha conexa
    while len(edges) < m:
        i, j = sorted(rng.choice(n, 2, replace=False))
        if (i, j) not in edges:
            edges.append((int(i), int(j)))
    return edges


# ----------------------------------------------------------------- Teorema 1 (chave A) Lyapunov / convergencia condicional
def test_theorem_A():
    out = {}
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    for col, (mode, kw) in enumerate([("neumann", dict(I=1.0)), ("dirichlet", dict(E=1.0)), ("thevenin", dict(E=1.0, gs=2.0))]):
        n, m = 7, 12
        edges = rand_graph(n, m, 3)
        net = Net(n, edges, 0, n - 1, mode=mode, k=1.0, gamma=2.0, **kw)
        rng = np.random.default_rng(11)
        worst_mono, dist = 0.0, []
        for r in range(6):
            g0 = rng.uniform(0.05, 3.0, m)
            tt, G, Fs = net.run(g0, 60, npts=600, return_F=True)
            worst_mono = max(worst_mono, float(np.max(np.diff(Fs))))
            gstar = net.minimizer(G[:, -1])
            dist.append(float(np.max(np.abs(G[:, -1] - gstar))))
            ax[col].plot(tt, Fs - net.F(gstar), lw=1.2)
        ax[col].set_yscale("log"); ax[col].set_title(f"{mode}: F(t) - F*"); ax[col].set_xlabel("t")
        gst = net.minimizer(np.ones(m))
        dph = net.dphi(gst)
        P = float(np.sum(gst * dph ** 2))
        out[mode] = dict(max_dF_dt_positive=worst_mono, max_dist_to_minimizer=max(dist),
                         P_diss=P, k_sum_g2=float(net.k * np.sum(gst ** 2)), n_pruned=int(np.sum(gst < 1e-6)))
    plt.tight_layout(); plt.savefig(FIG + "fig1_lyapunov.png"); plt.savefig(FIG + "fig1_lyapunov.svg", format="svg"); plt.savefig(FIG + "fig1_lyapunov.pdf", metadata={"CreationDate": None}); plt.close()
    RES["theorem_A"] = out


# ----------------------------------------------------------------- Teorema 2 (chave T2) caso c=0 gamma=2 (regua do meio)
def _envelope_err_fd(net, g, h=1e-6):
    """max_e |dJ/dg_e - (dphi_e)^2| por diferencas finitas centrais.

    Verifica numericamente a identidade de envelope POR CONDICAO DE CONTORNO:
    para os tres modos o co-conteudo J implementado satisfaz dJ/dg_e = +(dphi_e)^2
    (em Neumann, J = -P_N = -D_N, e a derivada de D_N e -(dphi_e)^2; o sinal
    troca exatamente ao passar para o co-conteudo)."""
    d = net.dphi(g)
    err = 0.0
    for e in range(len(g)):
        gp, gm = g.copy(), g.copy()
        gp[e] += h
        gm[e] -= h
        err = max(err, abs((net.J(gp) - net.J(gm)) / (2 * h) - d[e] ** 2))
    return float(err)


def test_theorem_2_c0_g2():
    """Teorema 2 — CASO ESPECIAL c=0, gamma=2 (regra do meio de Odum-Pinkerton).

    No NESS interior com c=0 e gamma=2 vale Sigma g (dphi)^2 = k Sigma g^2 = 2M,
    ponto a ponto (e e a propria condicao de estacionaridade grad F = 0), nos 3
    modos de fonte. Para c>0 ou gamma!=2 esta igualdade NAO vale: ver
    test_theorem_2_general (a exigencia D = 2C la falha deliberadamente)."""
    out = {}
    for mode, kw in [("neumann", dict(I=1.0)), ("dirichlet", dict(E=1.0)), ("thevenin", dict(E=1.0, gs=2.0))]:
        n, m = 5, 7
        edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 2), (1, 3), (2, 4)]
        net = Net(n, edges, 0, 4, mode=mode, k=1.0, gamma=2.0, c=0.0, **kw)
        g = net.minimizer(np.ones(m))
        P = float(np.sum(g * net.dphi(g) ** 2))   # dissipacao no NESS
        M2 = float(net.k * np.sum(g ** 2))        # 2M, com M = (k/2) Sigma g^2 (custo de manutencao)
        out[mode] = dict(P_diss=P, k_sum_g2=M2, abs_err=abs(P - M2),
                         grad_inf=float(np.max(np.abs(net.gradF(g)))),
                         envelope_err=_envelope_err_fd(net, g))
    RES["theorem_2"] = out
    print("test_theorem_2_c0_g2 ok")


# ----------------------------------------------------------------- Teorema 2 (chave T2G) identidade geral (c>0 e/ou gamma!=2)
def test_theorem_2_general():
    """Teorema 2 — identidade estacionaria GERAL D = gamma*C + (1-gamma)*c*Sigma g.

    Verificada em equilibrios com c>0 e/ou gamma!=2 (o caso c=0, gamma=2 esta em
    test_theorem_2_c0_g2). Exigir D = 2C fora desse caso FALHA deliberadamente:
    abs_D_minus_2C deve ser claramente nao-nulo. O terceiro caso e de fronteira
    (poda parcial): a identidade local vale apenas no suporte ativo E_+, mas a
    identidade somada permanece valida."""
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 2), (1, 3), (2, 4)]
    cases = [
        ("dirichlet_c0_g3",  dict(mode="dirichlet", E=1.0), 0.0, 3.0),  # interior, gamma != 2
        ("dirichlet_c01_g2", dict(mode="dirichlet", E=3.0), 0.1, 2.0),  # interior, c > 0
        ("neumann_c03_g2",   dict(mode="neumann", I=1.0),   0.3, 2.0),  # fronteira (poda parcial)
    ]
    out = {}
    for name, kw, c, gam in cases:
        net = Net(5, edges, 0, 4, k=1.0, gamma=gam, c=c, **kw)
        g = net.minimizer(np.ones(len(edges)))
        d = net.dphi(g)
        D = float(np.sum(g * d ** 2))
        Sg = float(g.sum())
        C = c * Sg + (net.k / gam) * float(np.sum(g ** gam))
        active = g > 1e-8
        out[name] = dict(c=c, gamma=gam, min_g=float(g.min()), n_active=int(active.sum()),
                         grad_active_inf=float(np.max(np.abs(net.gradF(g)[active]))) if active.any() else 0.0,
                         D=D, C=C,
                         resid_general=abs(D - (gam * C + (1 - gam) * c * Sg)),
                         abs_D_minus_2C=abs(D - 2 * C))
    RES["theorem_2_general"] = out
    print("test_theorem_2_general ok")


# ----------------------------------------------------------------- Teorema 3 (chave B) Hodge-Morse / espectro do Hessiano
def hessF_numeric(net, g, h=1e-6):
    m = len(g); H = np.zeros((m, m))
    for j in range(m):
        gp, gm = g.copy(), g.copy()
        gp[j] += h; gm[j] -= h
        H[:, j] = (net.gradF(gp) - net.gradF(gm)) / (2 * h)
    return (H + H.T) / 2


def test_theorem_B():
    out = {}
    # (i) gamma>1 : minimizador interior numa rede com ciclos (neumann)
    n = 6
    edges = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 5), (2, 4)]
    m = len(edges); beta1 = m - n + 1
    for gam in (1.5, 3.0):
        net = Net(n, edges, 0, n - 1, mode="neumann", I=1.0, k=1.0, gamma=gam)
        tt, G = net.run(np.ones(m), 400, npts=50)
        g = G[:, -1]
        grad = np.max(np.abs(net.gradF(g)))
        S = np.diag(g ** (gam / 2 - 1))
        H = hessF_numeric(net, g)
        M = np.linalg.inv(S) @ H @ np.linalg.inv(S) / net.k
        ev = np.sort(np.linalg.eigvalsh((M + M.T) / 2))
        out[f"neumann_gamma{gam}"] = dict(grad_inf=float(grad), n=n, m=m, beta1=beta1,
                                          eig_min=float(ev[0]), predicted_cycle=gam - 1, predicted_cut=gam + 1,
                                          n_eig_cycle=int(np.sum(np.abs(ev - (gam - 1)) < 1e-3)),
                                          n_eig_cut=int(np.sum(np.abs(ev - (gam + 1)) < 1e-3)),
                                          n_interior=int(np.sum(g > 1e-4)))
    # (ii) gamma<1 : ponto estacionario interior (sela) em grafo simetrico: losango, beta1 = 1
    edges2 = [(0, 1), (0, 2), (1, 3), (2, 3)]     # losango, beta1 = 1
    m2 = 4; n2 = 4
    gam = 0.5
    net = Net(n2, edges2, 0, 3, mode="neumann", I=1.0, k=1.0, gamma=gam)
    sol = brentq(lambda x: net.gradF(np.full(m2, x))[0], 1e-3, 50.0)
    g = np.full(m2, sol)
    S = np.diag(g ** (gam / 2 - 1))
    H = hessF_numeric(net, g)
    M = np.linalg.inv(S) @ H @ np.linalg.inv(S) / net.k
    ev = np.sort(np.linalg.eigvalsh((M + M.T) / 2))
    out["neumann_gamma0.5_diamond"] = dict(grad_inf=float(np.max(np.abs(net.gradF(g)))), eig=ev.tolist(),
                                           predicted=[gam - 1] * 1 + [gam + 1] * 3, beta1=1)
    # (iii) Thevenin: espectro com modo de escala
    gam = 0.7; gs = 3.0
    net = Net(n2, edges2, 0, 3, mode="thevenin", E=8.0, gs=gs, k=1.0, gamma=gam)
    sol = brentq(lambda x: net.gradF(np.full(m2, x))[0], 1e-3, 50.0)
    g = np.full(m2, sol)
    R = Reff(net, g)
    S = np.diag(g ** (gam / 2 - 1))
    H = hessF_numeric(net, g)
    M = np.linalg.inv(S) @ H @ np.linalg.inv(S) / net.k
    ev = np.sort(np.linalg.eigvalsh((M + M.T) / 2))
    pred = sorted([gam - 1] + [gam + 1] * (n2 - 2) + [gam - 1 + 2 / (1 + gs * R)])
    out["thevenin_gamma0.7_diamond"] = dict(grad_inf=float(np.max(np.abs(net.gradF(g)))), eig=ev.tolist(), predicted=pred,
                                            gs_R=gs * R)
    RES["theorem_B"] = out


# ----------------------------------------------------------------- Teorema 4(a) (chave pitch) pitchfork em gamma=1 (2 arestas paralelas)
def test_pitchfork():
    gams = np.linspace(0.5, 1.5, 21)
    asym = []
    for gam in gams:
        net = Net(2, [(0, 1), (0, 1)], 0, 1, mode="neumann", I=1.0, k=1.0, gamma=gam)
        tt, G = net.run(np.array([1.0, 1.02]), 400, npts=40)
        g = G[:, -1]
        asym.append(float((g[0] - g[1]) / g.sum()))
    fig, ax = plt.subplots(figsize=(5.8, 3.8))
    ax.plot(gams, np.abs(asym), "o-")
    ax.axvline(1.0, color="r", ls="--", label=r"$\gamma_c = 1$")
    ax.set_xlabel(r"expoente do custo de manutencao $\gamma$"); ax.set_ylabel(r"$|g_1-g_2|/(g_1+g_2)$")
    ax.set_title("2 canais paralelos (Neumann): perda de simetria"); ax.legend()
    plt.tight_layout(); plt.savefig(FIG + "fig2_pitchfork.png"); plt.savefig(FIG + "fig2_pitchfork.svg", format="svg"); plt.savefig(FIG + "fig2_pitchfork.pdf", metadata={"CreationDate": None}); plt.close()
    RES["pitchfork"] = dict(gamma=gams.tolist(), asym=asym)


# ----------------------------------------------------------------- Teorema 4(d) (chave chain) transcritica em cadeia (Dirichlet + custo linear c)
def test_chain_transcritical():
    c, k = 0.25, 1.0
    fig, ax = plt.subplots(figsize=(6.2, 4))
    out = {}
    for N in (1, 2, 3, 4):
        edges = [(i, i + 1) for i in range(N)]
        Vs = np.linspace(0.05, 5.0, 40)
        gnum, gth = [], []
        for V in Vs:
            net = Net(N + 1, edges, 0, N, mode="dirichlet", E=V, k=k, gamma=2.0, c=c)
            tt, G = net.run(np.full(N, 0.5), 400, npts=20)
            gnum.append(float(G[:, -1].mean()))
            gth.append(max(((V / N) ** 2 - c) / k, 0.0))
        ax.plot(Vs, gnum, "o", ms=3.5, color=f"C{N-1}")
        ax.plot(Vs, gth, "-", color=f"C{N-1}", label=f"N={N}: $V_c=N\\sqrt{{c}}={N*np.sqrt(c):.2f}$")
        out[N] = dict(max_abs_err=float(np.max(np.abs(np.array(gnum) - np.array(gth)))), Vc=float(N * np.sqrt(c)))
    ax.set_xlabel("V (potencial imposto)"); ax.set_ylabel(r"$g^*$ (condutancia por aresta)")
    ax.set_title("Emergencia de canais: transcritica exata em V_c = N sqrt(c)"); ax.legend(fontsize=8)
    plt.tight_layout(); plt.savefig(FIG + "fig3_chain.png"); plt.savefig(FIG + "fig3_chain.svg", format="svg"); plt.savefig(FIG + "fig3_chain.pdf", metadata={"CreationDate": None}); plt.close()
    RES["chain_transcritical"] = out


# ----------------------------------------------------------------- Teorema 4(c) (chave fold) dobra exata (1 canal + fonte de Thevenin, gamma<1)
def test_fold():
    k, gs, gam = 1.0, 1.0, 0.5
    gc = gs * (1 - gam) / (1 + gam)
    Ec = 2 / (1 + gam) * np.sqrt(k) * gc ** ((gam - 1) / 2)
    out = dict(g_c=gc, E_c=float(Ec))
    surv = {}
    for E in (0.9 * Ec, 1.0 * Ec * 1.01, 1.15 * Ec):
        row = {}
        for g0 in (0.02, 0.2, 1.0, 3.0):
            net = Net(2, [(0, 1)], 0, 1, mode="thevenin", E=E, gs=gs, k=k, gamma=gam)
            tt, G = net.run(np.array([g0]), 200, npts=30)
            row[g0] = float(G[0, -1])
        surv[f"{E:.4f}"] = row
    out["final_g_by_E_and_g0"] = surv
    # diagrama de bifurcacao analitico: ramos estacionarios g(E)
    gg = np.linspace(1e-3, 3, 4000)
    Eg = np.sqrt(k) * gg ** ((gam - 1) / 2) * (gg + gs) / gs     # E(g) de dphi^2 = k g^(gam-1)
    stab = (gam - 1 + 2 * gg / (gg + gs)) > 0
    fig, ax = plt.subplots(figsize=(5.8, 3.9))
    ax.plot(Eg[stab], gg[stab], "b-", label="estavel"); ax.plot(Eg[~stab], gg[~stab], "r--", label="instavel (separatriz)")
    ax.axvline(Ec, color="k", ls=":"); ax.plot([Ec], [gc], "ko")
    ax.set_xlim(1.2, 3.2); ax.set_ylim(0, 3)
    ax.set_xlabel("E (forca imposta)"); ax.set_ylabel(r"$g^*$")
    ax.set_title(r"Dobra exata: $E_c=\frac{2\sqrt{k}}{1+\gamma}\,[g_s\frac{1-\gamma}{1+\gamma}]^{(\gamma-1)/2}$", fontsize=10)
    ax.legend(); plt.tight_layout(); plt.savefig(FIG + "fig4_fold.png"); plt.savefig(FIG + "fig4_fold.svg", format="svg"); plt.savefig(FIG + "fig4_fold.pdf", metadata={"CreationDate": None}); plt.close()
    RES["fold"] = out


# ----------------------------------------------------------------- F2-1 (chave foldG) dobra em redes gerais
def _simple_paths(edges, s, t):
    """Todos os caminhos simples s->t, como listas de indices de aresta."""
    adj = {}
    for e, (i, j) in enumerate(edges):
        adj.setdefault(i, []).append((j, e)); adj.setdefault(j, []).append((i, e))
    out = []

    def dfs(v, seen, pe):
        if v == t:
            out.append(list(pe)); return
        for w, e in adj.get(v, []):
            if w not in seen:
                dfs(w, seen | {w}, pe + [e])
    dfs(s, {s}, [])
    return out


def fold_path_theory(L, gam, k=1.0, gs=1.0):
    """Dobra EXATA de um caminho de L arestas em serie (fonte de Thevenin, gamma<1).

    Estacionariedade em serie => mesma corrente I em todas as arestas =>
    I^2 = k g^(gamma+1) => g igual em todas, e  E(g) = sqrt(k) g^((gamma-1)/2) (L + g/gs).
    dE/dg = 0  =>  g_c = L gs (1-gamma)/(1+gamma),  E_c = (2 sqrt(k)/(1+gamma)) L g_c^((gamma-1)/2)
    = L^((1+gamma)/2) * E_c(L=1).  Ramo estavel: g > g_c (dE/dg > 0).
    """
    gc = L * gs * (1 - gam) / (1 + gam)
    Ec = 2 * np.sqrt(k) / (1 + gam) * L * gc ** ((gam - 1) / 2)
    return float(gc), float(Ec)


def _path_branch_g(E, L, gam, k=1.0, gs=1.0):
    """Condutancia g* do ramo estavel (g > g_c) do caminho de L arestas para uma fonte E."""
    gc, _ = fold_path_theory(L, gam, k, gs)
    fE = lambda g: np.sqrt(k) * g ** ((gam - 1) / 2) * (L + g / gs) - E
    return float(brentq(fE, gc, 1e3))


def test_fold_general():
    """F2-1 (evidencia numerica): dobra em redes gerais, gamma<1, fonte de Thevenin.

    Resultado exato (reducao em serie): cada caminho simples de L arestas tem
    E_c(L) = L^((1+gamma)/2) E_c(1). Caso k_e iguais do teorema (ver foldH e
    docs/f2-1-dobra-redes-gerais.md): a dobra da REDE (menor E com equilibrio nao
    nulo) e a do caminho mais curto, E_c(L_min); o ramo simetrico com todos os caminhos ativos (ex.: losango, E_c=3.51) e instavel
    a quebra de simetria (vence-o-vencedor, cf. pitchfork).
    Para cada grafo: (i) abaixo de 0.995 E_c nenhuma CI (caminho mais curto + 8
    CIs aleatorias de suporte pleno) sobrevive; (ii) acima de 1.005 E_c a CI do
    caminho mais curto converge ao ramo teorico g*(E) com suporte so no caminho.
    """
    gam, gs, k = 0.5, 1.0, 1.0
    graphs = {
        "canal":      ([(0, 1)], 2, 1),
        "losango":    ([(0, 1), (0, 2), (1, 3), (2, 3)], 4, 3),
        "wheatstone": ([(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)], 4, 3),
        "theta_L3":   ([(0, 1), (1, 2), (2, 5), (0, 3), (3, 4), (4, 6), (6, 5), (1, 4)], 7, 5),
    }
    rng = np.random.default_rng(7)
    out = {"gamma": gam, "k": k, "gs": gs, "graphs": {}}

    def final_g(edges, n, t, E, g0):
        net = Net(n, edges, 0, t, mode="thevenin", E=E, gs=gs, k=k, gamma=gam)
        _, G = net.run(np.asarray(g0, float), 400, npts=10)
        return G[:, -1]

    for name, (edges, n, t) in graphs.items():
        m = len(edges)
        paths = _simple_paths(edges, 0, t)
        p_short = min(paths, key=len)
        L = len(p_short)
        gc, Ec = fold_path_theory(L, gam, k, gs)
        g_path = np.full(m, 1e-6); g_path[p_short] = 3.0
        below_runs = [final_g(edges, n, t, 0.995 * Ec, g_path)]
        for _ in range(8):
            below_runs.append(final_g(edges, n, t, 0.995 * Ec, rng.uniform(0.5, 4.0, m)))
        Eup = 1.005 * Ec
        g_up = final_g(edges, n, t, Eup, g_path)
        g_th = _path_branch_g(Eup, L, gam, k, gs)
        off = np.ones(m, bool); off[p_short] = False
        out["graphs"][name] = dict(
            n=n, m=m, n_paths=len(paths), L_min=L, g_c=gc, E_c_pred=Ec,
            max_g_below=float(max(r.max() for r in below_runs)),
            g_above_path=float(g_up[p_short].mean()),
            g_above_theory=g_th,
            rel_err_g_above=float(abs(g_up[p_short].mean() - g_th) / g_th),
            max_g_off_path_above=float(g_up[off].max()) if off.any() else 0.0,
            E_c_per_path_length={str(l): fold_path_theory(l, gam, k, gs)[1]
                                 for l in sorted({len(p) for p in paths})},
        )
    RES["fold_general"] = out
    print("test_fold_general ok")


# ----------------------------------------------------------------- F2-1 (chave foldH) teorema da dobra de rede
def fold_threshold(K, gam, gs=1.0):
    """Limiar de dobra de um caminho em serie com 'comprimento' K = sum_e k_e^(1/(1+gamma)).

    Em serie, I = corrente comum; queda por aresta  Dphi_e = k_e^a I^(-b)  (a = 1/(1+gamma),
    b = (1-gamma)/(1+gamma)) e  E(I) = I/gs + K I^(-b).  E'(I) = 0  =>  I*^(1+b) = b K gs  e
    E_c = h(K) = I* (1+b)/(b gs).  Devolve (I*, E_c).  Com k_e = 1 e K = L recupera E_c(L).
    """
    a, b = 1 / (1 + gam), (1 - gam) / (1 + gam)
    Is = (b * K * gs) ** (1 / (1 + b))
    return float(Is), float(Is * (1 + b) / (b * gs))


def shortest_weighted_path(edges, kvec, s, t, gam):
    """Dijkstra com pesos w_e = k_e^(1/(1+gamma)); devolve (K_min, indices das arestas do caminho)."""
    import heapq
    w = np.asarray(kvec, float) ** (1 / (1 + gam))
    adj = {}
    for e, (i, j) in enumerate(edges):
        adj.setdefault(i, []).append((j, e)); adj.setdefault(j, []).append((i, e))
    dist, prev, pq = {s: 0.0}, {}, [(0.0, s)]
    while pq:
        d, v = heapq.heappop(pq)
        if d > dist.get(v, np.inf):
            continue
        for u, e in adj.get(v, []):
            nd = d + w[e]
            if nd < dist.get(u, np.inf) - 1e-15:
                dist[u], prev[u] = nd, (v, e)
                heapq.heappush(pq, (nd, u))
    path, v = [], t
    while v != s:
        v, e = prev[v]; path.append(e)
    return float(dist[t]), path[::-1]


def path_branch(E, kpath, gam, gs=1.0, stable=True):
    """Ramo do caminho para a fonte E (E >= E_c): estavel (I > I*) ou instavel (I < I*).
    Devolve g_e = (I^2/k_e)^(1/(1+gamma)) por aresta do caminho. Estabilidade <=> Hessiano de F
    positivo definido <=> s = sum 1/g_e < (1+gamma)/((1-gamma) gs)  (prova em docs/f2-1-...md §3.3)."""
    kpath = np.asarray(kpath, float)
    K = float(np.sum(kpath ** (1 / (1 + gam))))
    b = (1 - gam) / (1 + gam)
    Is, Ec = fold_threshold(K, gam, gs)
    fE = lambda x: x / gs + K * x ** (-b) - E
    I = brentq(fE, Is, E * gs) if stable else brentq(fE, 1e-12, Is)
    return (I ** 2 / kpath) ** (1 / (1 + gam))


def path_stable_branch(E, kpath, gam, gs=1.0):
    return path_branch(E, kpath, gam, gs, stable=True)


def test_fold_network_theorem():
    """F2-1: TEOREMA da dobra de rede (c=0, gamma<1, Thevenin) -- verificacao numerica.

    Teorema: o menor E com equilibrio nao nulo e  E_c(G) = h(K_min), K_min = distancia s-t com
    pesos k_e^(1/(1+gamma)) (Dijkstra). Prova em docs/f2-1-dobra-redes-gerais.md (§3).
    Aqui, em arestas HETEROGENEAS (k_e diferentes) e em grafos aleatorios:
      (i)  abaixo de 0.99 E_c nenhuma CI (caminho otimo + 3 de suporte pleno) sobrevive;
      (ii) acima de 1.02 E_c a CI do caminho otimo converge ao ramo estavel teorico (<1e-4) com
           as demais arestas podadas;
      (iii) no grafo 'hetero_trap' o caminho de MENOS arestas NAO e o otimo (a conjectura
           'caminho mais curto em numero de arestas' so vale para k_e iguais).
    """
    gam, gs = 0.5, 1.0
    rng = np.random.default_rng(11)
    cases = {
        # A=0-1-3 (2 arestas, k=4)  vs  B=0-2-4-3 (3 arestas, k=0.25); aresta cruzada (1,2)
        "hetero_trap": ([(0, 1), (1, 3), (0, 2), (2, 4), (4, 3), (1, 2)], 5, 3,
                        [4.0, 4.0, 0.25, 0.25, 0.25, 1.0]),
    }
    for sd in (1, 2, 3, 4):
        edges = rand_graph(7, 11, sd)
        cases[f"aleatorio_{sd}"] = (edges, 7, 6, list(np.exp(rng.normal(0, 0.8, len(edges)))))
    out = {"gamma": gam, "gs": gs, "graphs": {}}

    def final_g(edges, n, t, kv, E, g0):
        net = Net(n, edges, 0, t, mode="thevenin", E=E, gs=gs, k=np.asarray(kv, float), gamma=gam)
        _, G = net.run(np.asarray(g0, float), 600, npts=10)
        return G[:, -1]

    for name, (edges, n, t, kv) in cases.items():
        m = len(edges)
        kv = np.asarray(kv, float)
        K, path = shortest_weighted_path(edges, kv, 0, t, gam)
        Is, Ec = fold_threshold(K, gam, gs)
        hop_path = min(_simple_paths(edges, 0, t), key=len)
        K_hop = float(np.sum(kv[hop_path] ** (1 / (1 + gam))))
        g_path = np.full(m, 1e-6); g_path[path] = 3.0
        runs = [final_g(edges, n, t, kv, 0.99 * Ec, g_path)]
        for _ in range(3):
            runs.append(final_g(edges, n, t, kv, 0.99 * Ec, rng.uniform(0.5, 4.0, m)))
        Eup = 1.02 * Ec
        g_up = final_g(edges, n, t, kv, Eup, g_path)
        g_th = path_stable_branch(Eup, kv[path], gam, gs)
        off = np.ones(m, bool); off[path] = False
        out["graphs"][name] = dict(
            n=n, m=m, k=[float(x) for x in kv], path=[int(e) for e in path], L_path=len(path),
            L_hops_min=len(hop_path), K_min=K, K_hop_path=K_hop, E_c=Ec, I_star=Is,
            E_c_hop_path=fold_threshold(K_hop, gam, gs)[1],
            max_g_below=float(max(r.max() for r in runs)),
            rel_err_g_above=float(np.max(np.abs(g_up[path] - g_th) / g_th)),
            max_g_off_path_above=float(g_up[off].max()) if off.any() else 0.0)
    RES["fold_network"] = out
    print("test_fold_network_theorem ok")


# ----------------------------------------------------------------- F2-1 c>0 (chave foldC) dobra com custo linear
def phi_edge(i, k, gam, c):
    """Queda de potencial |dphi| no equilibrio de uma aresta com custo linear c >= 0.

    Lei de aresta (equilibrio de tau gdot = g(dphi^2 - c - k g^(gamma-1))):
    dphi^2 = c + k g^(gamma-1); eliminando g via i = g dphi, sobra a forma
    canonica implicita

        (dphi^2 - c) * dphi^(gamma-1) = k * i^(gamma-1),   dphi > sqrt(c).

    O lado esquerdo e estritamente crescente (derivada
    dphi^(gamma-2)[(1+gamma)dphi^2 + (1-gamma)c] > 0) e cobre (0, inf), entao
    a raiz e unica (brentq). Com c = 0 recupera a lei de potencia
    dphi = k^a i^(-b), a = 1/(1+gamma), b = (1-gamma)/(1+gamma).
    Obs. de metodo: o (★) em docs/teoria §1.2 tinha 1-gamma no expoente de
    dphi; a forma correta e gamma-1 (checada contra dphi^2 = c + k g^(g-1)).
    """
    if c <= 0.0:
        return float(k ** (1.0 / (1.0 + gam)) * i ** (-(1.0 - gam) / (1.0 + gam)))
    f = lambda p: (p * p - c) * p ** (gam - 1.0) - k * i ** (gam - 1.0)
    lo = float(np.sqrt(c))                     # f(lo) = -k i^(gamma-1) < 0
    hi = max(2.0 * lo, k ** (1.0 / (1.0 + gam)) * i ** (-(1.0 - gam) / (1.0 + gam)))
    while f(hi) < 0.0:
        hi *= 2.0
    return float(brentq(f, lo, hi, xtol=1e-14, rtol=8.9e-16))


def phi_edge_deriv(i, k, gam, c):
    """dPhi/di em forma fechada (derivando (★) implicitamente, g = i/Phi):

        Phi'(i) = -k(1-gamma) / [ g^(2-gamma) (2c + (1+gamma) k g^(gamma-1)) ] < 0.
    """
    p = phi_edge(i, k, gam, c)
    g = i / p
    return float(-k * (1.0 - gam) / (g ** (2.0 - gam) * (2.0 * c + (1.0 + gam) * k * g ** (gam - 1.0))))


def E_path(I, kpath, gam, gs=1.0, c=0.0):
    """E(I) = I/gs + sum_e Phi_e(I): funcional do caminho em serie (c >= 0)."""
    return float(I / gs + sum(phi_edge(I, float(k), gam, c) for k in np.atleast_1d(kpath)))


def E_path_dE(I, kpath, gam, gs=1.0, c=0.0):
    """E'(I) = 1/gs + sum_e Phi'_e(I); crescente pois E'' = sum Phi'' > 0."""
    return float(1.0 / gs + sum(phi_edge_deriv(I, float(k), gam, c) for k in np.atleast_1d(kpath)))


def fold_cost_threshold(kpath, gam, gs=1.0, c=0.0):
    """(I*, E_c) do caminho com custo c: unico minimo de E (E'' = sum Phi'' > 0).

    Com c = 0 cai no caso de potencia pura (fold_threshold com K = sum k^a).
    """
    kpath = np.atleast_1d(np.asarray(kpath, float))
    if c <= 0.0:
        return fold_threshold(float(np.sum(kpath ** (1.0 / (1.0 + gam)))), gam, gs)
    dE = lambda x: E_path_dE(x, kpath, gam, gs, c)
    lo = hi = 1.0
    for _ in range(80):
        if dE(lo) < 0.0:
            break
        lo *= 0.1
    for _ in range(80):
        if dE(hi) > 0.0:
            break
        hi *= 2.0
    Is = float(brentq(dE, lo, hi, xtol=1e-14, rtol=8.9e-16))
    return Is, E_path(Is, kpath, gam, gs, c)


def fold_cost_branches(E, kpath, gam, gs=1.0, c=0.0):
    """Ramos (I-, I+) do caminho para a fonte E >= E_c (dobram em I*)."""
    Is, Ec = fold_cost_threshold(kpath, gam, gs, c)
    if E < Ec - 1e-9:
        raise ValueError(f"E={E} < E_c={Ec}")
    if E <= Ec * (1 + 1e-12):
        return Is, Is
    f = lambda x: E_path(x, kpath, gam, gs, c) - E
    lo, hi = Is, Is
    for _ in range(200):
        if f(lo) > 0.0:
            break
        lo *= 0.1
    for _ in range(200):
        if f(hi) > 0.0:
            break
        hi *= 2.0
    return (float(brentq(f, lo, Is, xtol=1e-14, rtol=8.9e-16)),
            float(brentq(f, Is, hi, xtol=1e-14, rtol=8.9e-16)))


def test_fold_cost():
    """F2-1 com custo linear c > 0 (chave foldC): a dobra persiste.

    Prova em docs/teoria-aberto-desenvolvimento-continuidade.md §1.2: lei de
    aresta (dphi^2-c) dphi^(g-1) = k i^(g-1), funcional de caminho E(I) =
    I/gs + sum Phi_e(I) com E'' = sum Phi'' > 0 (unico minimo I*),
    E_c(G) = min_P min_I E_P(I) e estabilidade do ramo ativo <=> I > I*.
    Aqui: (a) lei de aresta (residuo, Phi' fechada vs DF, convexidade, c->0);
    (b) em 3 grafos (1 heterogeneo): abaixo de 0.99 E_c nada sobrevive, acima
    de 1.02 E_c o caminho otimo converge ao ramo teorico e as demais arestas
    sao podadas; (c) hessiano restrito ao caminho: PD em I+, exatamente um
    autovalor negativo em I-, singular (nao degenerada) no dobramento.
    """
    gam, gs, c = 0.5, 1.0, 0.25
    out = {"gamma": gam, "gs": gs, "c": c, "graphs": {}}

    # --- (a) lei de aresta -------------------------------------------------
    res, dfd, sec_min, c0 = 0.0, 0.0, np.inf, 0.0
    pmin_ratio, dphi_max, c_raise = np.inf, -np.inf, np.inf
    for k in (0.25, 1.0, 4.0):
        for i in np.logspace(-3, 3, 13):
            p = phi_edge(i, k, gam, c)
            g = i / p
            res = max(res, abs(p * p - c - k * g ** (gam - 1.0)))
            pmin_ratio = min(pmin_ratio, p / np.sqrt(c))
            h = 1e-5 * i
            pp, pm = phi_edge(i + h, k, gam, c), phi_edge(i - h, k, gam, c)
            dphi_max = max(dphi_max, phi_edge_deriv(i, k, gam, c))
            dfd = max(dfd, abs((pp - pm) / (2 * h) - phi_edge_deriv(i, k, gam, c))
                      / abs(phi_edge_deriv(i, k, gam, c)))
            sec_min = min(sec_min, (pp - 2 * p + pm) / h ** 2)
            p0, pn = phi_edge(i, k, gam, 0.0), phi_edge(i, k, gam, 1e-9)
            c0 = max(c0, abs(pn - p0) / p0)
            c_raise = min(c_raise, p - p0)
    out["edge_law"] = dict(max_residual=res, min_phi_over_sqrt_c=pmin_ratio,
                           max_dPhi_closed=dphi_max, max_relerr_dPhi_vs_fd=dfd,
                           min_second_diff=sec_min, max_relerr_c1e9_to_c0=c0,
                           min_phi_c_minus_c0=c_raise)

    # --- (b,c) por grafo ---------------------------------------------------
    graphs = {
        "hetero_trap": ([(0, 1), (1, 3), (0, 2), (2, 4), (4, 3), (1, 2)], 5, 3,
                        [4.0, 4.0, 0.25, 0.25, 0.25, 1.0]),
        "losango":    ([(0, 1), (0, 2), (1, 3), (2, 3)], 4, 3, [1.0] * 4),
        "theta_L3":   ([(0, 1), (1, 2), (2, 5), (0, 3), (3, 4), (4, 6), (6, 5), (1, 4)],
                       7, 5, [1.0] * 8),
    }
    rng = np.random.default_rng(23)
    for name, (edges, n, t, kv) in graphs.items():
        kv = np.asarray(kv, float)
        m = len(edges)
        paths = _simple_paths(edges, 0, t)
        Ecs = {tuple(P): fold_cost_threshold(kv[P], gam, gs, c) for P in paths}
        Pstar, (Is, Ec) = min(Ecs.items(), key=lambda it: it[1][1])
        Pidx = list(Pstar)

        def final_g(E, g0):
            net = Net(n, edges, 0, t, mode="thevenin", E=E, gs=gs, k=kv, gamma=gam, c=c)
            _, G = net.run(np.asarray(g0, float), 600, npts=10)
            return G[:, -1]

        g_path = np.full(m, 1e-6); g_path[Pidx] = 3.0
        runs = [final_g(0.99 * Ec, g_path)]
        runs += [final_g(0.99 * Ec, rng.uniform(0.5, 4.0, m)) for _ in range(3)]
        Eup = 1.02 * Ec
        g_up = final_g(Eup, g_path)
        Im, Ip = fold_cost_branches(Eup, kv[Pidx], gam, gs, c)
        g_th = np.array([Ip / phi_edge(Ip, kv[e], gam, c) for e in Pstar])

        def branch_g(Iv):
            g = np.zeros(m)
            for e in Pstar:
                g[e] = Iv / phi_edge(Iv, kv[e], gam, c)
            return g

        blk = np.ix_(Pidx, Pidx)
        net = Net(n, edges, 0, t, mode="thevenin", E=Eup, gs=gs, k=kv, gamma=gam, c=c)
        eig_m = np.linalg.eigvalsh(hessF_numeric(net, branch_g(Im))[blk])
        eig_p = np.linalg.eigvalsh(hessF_numeric(net, branch_g(Ip))[blk])
        netf = Net(n, edges, 0, t, mode="thevenin", E=Ec, gs=gs, k=kv, gamma=gam, c=c)
        g_star = branch_g(Is)
        eig_f = np.linalg.eigvalsh(hessF_numeric(netf, g_star)[blk])
        grad_star = float(np.max(np.abs(netf.gradF(g_star)[Pidx])))

        K0 = float(np.sum(kv[Pidx] ** (1.0 / (1 + gam))))
        Ec0 = fold_threshold(K0, gam, gs)[1]
        Ec01 = fold_cost_threshold(kv[Pidx], gam, gs, 1e-9)[1]
        off = np.ones(m, bool); off[Pidx] = False
        out["graphs"][name] = dict(
            n=n, m=m, n_paths=len(paths), path=[int(e) for e in Pstar], L_path=len(Pstar),
            E_c=Ec, I_star=Is,
            dE_star=abs(E_path_dE(Is, kv[Pidx], gam, gs, c)),
            E_c_c0=Ec0, E_c_c_1e9=Ec01,
            E_c_per_path_length={str(l): min(v[1] for kk, v in Ecs.items() if len(kk) == l)
                                 for l in sorted({len(kk) for kk in Ecs})},
            I_minus=Im, I_plus=Ip,
            max_g_below=float(max(r.max() for r in runs)),
            g_above_path=float(g_up[Pidx].mean()),
            g_above_theory=float(g_th.mean()),
            rel_err_g_above=float(np.max(np.abs(g_up[Pidx] - g_th) / g_th)),
            max_g_off_path_above=float(g_up[off].max()) if off.any() else 0.0,
            eig_plus_min=float(eig_p.min()), eig_minus_min=float(eig_m.min()),
            eig_minus_n_neg=int(np.sum(eig_m < -1e-6)),
            fold_min_abs_eig=float(np.min(np.abs(eig_f))), fold_grad_inf=grad_star)
    RES["fold_cost"] = out
    print("test_fold_cost ok")


# ---------------------------------------------------- §1.3 (chave sec13) extensões de F2-1
def E_path_het(I, kv, gv, cv, gs=1.0):
    """E(I) = I/gs + sum_e Phi_e(I) com (k_e, gamma_e, c_e) POR ARESTA (§1.4)."""
    return float(I / gs + sum(phi_edge(I, float(k), float(g), float(c))
                              for k, g, c in zip(np.atleast_1d(kv), np.atleast_1d(gv),
                                                np.atleast_1d(cv))))


def E_path_dE_het(I, kv, gv, cv, gs=1.0):
    """E'(I) = 1/gs + sum_e Phi'_e(I); com gamma_e < 1, E'' = sum Phi'' > 0."""
    return float(1.0 / gs + sum(phi_edge_deriv(I, float(k), float(g), float(c))
                                for k, g, c in zip(np.atleast_1d(kv), np.atleast_1d(gv),
                                                  np.atleast_1d(cv))))


def fold_het_threshold(kv, gv, cv, gs=1.0):
    """(I*, E_c) do caminho heterogeneo (gamma_e/c_e por aresta; §1.4).

    Alguma aresta com gamma_e < 1: dobra classica (unico minimo de E, E'' > 0).
    Todas com gamma_e >= 1: SEM dobra — E' > 0 sempre e o limiar de existencia
    e E_c = sum_e Phi_e(0+) (gamma=1: sqrt(c+k); gamma>1: sqrt(c)) com I* = 0.
    """
    kv = np.atleast_1d(np.asarray(kv, float))
    gv = np.atleast_1d(np.asarray(gv, float))
    cv = np.atleast_1d(np.asarray(cv, float))
    if float(np.min(gv)) >= 1.0:
        phi0 = [np.sqrt(c + k) if g == 1.0 else np.sqrt(c) for k, g, c in zip(kv, gv, cv)]
        return 0.0, float(np.sum(phi0))
    if float(np.max(gv)) >= 1.0:
        raise ValueError("misto gamma<1/gamma>=1: fora do escopo verificado (§1.4/§1.5)")
    dE = lambda x: E_path_dE_het(x, kv, gv, cv, gs)
    lo = hi = 1.0
    for _ in range(80):
        if dE(lo) < 0.0:
            break
        lo *= 0.1
    for _ in range(80):
        if dE(hi) > 0.0:
            break
        hi *= 2.0
    Is = float(brentq(dE, lo, hi, xtol=1e-14, rtol=8.9e-16))
    return Is, E_path_het(Is, kv, gv, cv, gs)


def fold_het_branches(E, kv, gv, cv, gs=1.0):
    """(I-, I+) do caminho heterogeneo; sem dobra (gamma_e >= 1): I- = I+ = I unico."""
    kv = np.atleast_1d(np.asarray(kv, float))
    gv = np.atleast_1d(np.asarray(gv, float))
    cv = np.atleast_1d(np.asarray(cv, float))
    Is, Ec = fold_het_threshold(kv, gv, cv, gs)
    if E < Ec - 1e-9:
        raise ValueError(f"E={E} < E_c={Ec}")
    f = lambda x: E_path_het(x, kv, gv, cv, gs) - E
    if float(np.min(gv)) >= 1.0:
        hi = max(E * gs, 1.0)
        for _ in range(200):
            if f(hi) > 0.0:
                break
            hi *= 2.0
        I = float(brentq(f, 1e-12, hi, xtol=1e-14, rtol=8.9e-16))
        return I, I
    if E <= Ec * (1 + 1e-12):
        return Is, Is
    lo, hi = Is, Is
    for _ in range(200):
        if f(lo) > 0.0:
            break
        lo *= 0.1
    for _ in range(200):
        if f(hi) > 0.0:
            break
        hi *= 2.0
    return (float(brentq(f, lo, Is, xtol=1e-14, rtol=8.9e-16)),
            float(brentq(f, Is, hi, xtol=1e-14, rtol=8.9e-16)))


def test_sec13():
    """§1.3 do doc de teoria (F2-1): tres extensoes do teorema da dobra.

    (a) gamma_e/c_e HETEROGENEOS POR ARESTA (§1.4): lei de aresta por aresta
        (phi^2-c_e) phi^(g_e-1) = k_e i^(g_e-1), funcional de caminho
        E_P(I) = I/gs + sum Phi_e(I) com E'' = sum Phi'' > 0 e
        E_c(G) = min_P E_c(P); abaixo de 0.99 E_c tudo extingue, acima o estado
        converge ao ramo I+, com exatamente um autovalor negativo em I- e
        singularidade (nao degenerada) na dobra.
    (b) NEUMANN (corrente imposta) E GAMMA >= 1 (§1.5): em cadeia o equilibrio
        g_e = I/Phi_e(I) existe e e estavel para TODO I > 0 (sem dobra); no
        losango Neumann com gamma < 1 o equilibrio interior simetrico e sela e
        as duas faces (ramo esq/dir) sao estaveis — bistabilidade; Thevenin com
        gamma >= 1: F convexa -> sem dobra, limiar E_c = sum sqrt(c+k) (gamma=1)
        ou sum sqrt(c) (gamma>1), equilibrio UNICO estavel acima e extincao
        abaixo (assintotica; sem extincao em tempo finito para gamma >= 1).
    (c) BACIAS DE ATRACAO (§1.6): grade 12x12 (x = g0 no caminho otimo,
        y = g0 no resto) em hetero_trap com E = 1.15 E_c — exatamente dois
        atraedores (extincao e ramo I+), F monotone ao longo de TODA
        trajetoria, pares de CI com o MESMO F(0) em bacias DIFERENTES (o
        funcional nao particiona as bacias) e a sela I- separa: +eps -> I+,
        -eps -> extincao. Figura: fig8_basins.
    """
    out = {}

    # ================= (a) heterogeneos gamma_e, c_e =================
    rng = np.random.default_rng(1301)
    graphs = {
        "het_trap": ([(0, 1), (1, 3), (0, 2), (2, 4), (4, 3), (1, 2)], 5, 3,
                     [4.0, 4.0, 0.25, 0.25, 0.25, 1.0],
                     [0.35, 0.55, 0.45, 0.65, 0.50, 0.60],
                     [0.10, 0.20, 0.05, 0.15, 0.25, 0.10]),
        "het_losango": ([(0, 1), (0, 2), (1, 3), (2, 3)], 4, 3,
                        [1.0, 2.0, 0.5, 1.5], [0.5] * 4, [0.0, 0.1, 0.3, 0.2]),
        "het_theta": ([(0, 1), (1, 2), (2, 5), (0, 3), (3, 4), (4, 6), (6, 5), (1, 4)],
                      7, 5, list(np.exp(rng.normal(0, 0.7, 8))),
                      list(rng.uniform(0.3, 0.75, 8)), list(rng.uniform(0.0, 0.25, 8))),
    }
    gs_src = 1.0
    out["hetero"] = {"graphs": {}}
    for name, (edges, n, t, kv, gv, cv) in graphs.items():
        kv, gv, cv = (np.asarray(a, float) for a in (kv, gv, cv))
        m = len(edges)
        paths = _simple_paths(edges, 0, t)
        Ecs = {tuple(P): fold_het_threshold(kv[P], gv[P], cv[P], gs_src) for P in paths}
        Pstar, (Is, Ec) = min(Ecs.items(), key=lambda it: it[1][1])
        Pidx = list(Pstar)

        def branch(Iv, P=Pidx):
            g = np.zeros(m)
            for e in P:
                g[e] = Iv / phi_edge(Iv, kv[e], gv[e], cv[e])
            return g

        def final(E, g0):
            net = Net(n, edges, 0, t, mode="thevenin", E=E, gs=gs_src,
                      k=kv, gamma=gv, c=cv)
            _, G = net.run(np.asarray(g0, float), 600, npts=10)
            return G[:, -1]

        g_path = np.full(m, 1e-6); g_path[Pidx] = 3.0
        runs = [final(0.99 * Ec, g_path)]
        runs += [final(0.99 * Ec, rng.uniform(0.5, 4.0, m)) for _ in range(3)]
        Eup = 1.02 * Ec
        g_up = final(Eup, g_path)
        Im, Ip = fold_het_branches(Eup, kv[Pidx], gv[Pidx], cv[Pidx], gs_src)
        g_th = branch(Ip)
        blk = np.ix_(Pidx, Pidx)
        net_up = Net(n, edges, 0, t, mode="thevenin", E=Eup, gs=gs_src,
                     k=kv, gamma=gv, c=cv)
        eig_p = np.linalg.eigvalsh(hessF_numeric(net_up, branch(Ip))[blk])
        eig_m = np.linalg.eigvalsh(hessF_numeric(net_up, branch(Im))[blk])
        net_f = Net(n, edges, 0, t, mode="thevenin", E=Ec, gs=gs_src,
                    k=kv, gamma=gv, c=cv)
        g_star = branch(Is)
        eig_f = np.linalg.eigvalsh(hessF_numeric(net_f, g_star)[blk])
        grad_f = float(np.max(np.abs(net_f.gradF(g_star)[Pidx])))
        dphi_b = net_f.dphi(g_star)
        law = float(np.max(np.abs(dphi_b[Pidx] ** 2 - cv[Pidx]
                                  - kv[Pidx] * g_star[Pidx] ** (gv[Pidx] - 1.0))))
        off = np.ones(m, bool); off[Pidx] = False
        out["hetero"]["graphs"][name] = dict(
            n=n, m=m, n_paths=len(paths), path=[int(e) for e in Pstar],
            gamma_e=[float(x) for x in gv], c_e=[float(x) for x in cv],
            E_c=Ec, I_star=Is, I_minus=Im, I_plus=Ip,
            max_g_below=float(max(r.max() for r in runs)),
            rel_err_g_above=float(np.max(np.abs(g_up[Pidx] - g_th[Pidx]) / g_th[Pidx])),
            max_g_off_path_above=float(g_up[off].max()) if off.any() else 0.0,
            eig_plus_min=float(eig_p.min()), eig_minus_min=float(eig_m.min()),
            eig_minus_n_neg=int(np.sum(eig_m < -1e-6)),
            fold_min_abs_eig=float(np.min(np.abs(eig_f))), fold_grad_inf=grad_f,
            edge_law_res=law)
        out["hetero"]["graphs"][name].update(
            e_c_p={str(list(p)): float(v[1]) for p, v in Ecs.items()},
            n_above=int(np.sum(g_up > 1e-3)))
    # acima de E_c o I+ bate com a teoria do caminho vencedor; abaixo tudo morre
    hv = out["hetero"]["graphs"]
    out["hetero"]["summary"] = dict(
        max_Ec=max(v["E_c"] for v in hv.values()),
        min_Ec=min(v["E_c"] for v in hv.values()),
        max_rel_err_g_plus=max(v["rel_err_g_above"] for v in hv.values()),
        max_g_below=max(v["max_g_below"] for v in hv.values()),
        n_saddle_neg=int(sum(v["eig_minus_n_neg"] >= 1 for v in hv.values())),
        max_edge_law_res=max(v["edge_law_res"] for v in hv.values()),
        max_off_path_g=max(v["max_g_off_path_above"] for v in hv.values()),
        n_graphs=len(hv))

    # ================= (b) Neumann (corrente imposta) e gamma >= 1 =================
    out["neumann"] = {}
    # cadeia: equilibrio g_e = I/Phi_e(I) existe, e estavel, para TODO I (sem dobra)
    chain = [(0, 1), (1, 2), (2, 3)]
    kc = np.array([1.0, 2.0, 0.5]); cc = np.array([0.0, 0.2, 0.1])
    gmc = 0.5
    net_ch = Net(4, chain, 0, 3, mode="neumann", I=1.0, k=kc, gamma=gmc, c=cc)
    max_err, min_lam = 0.0, np.inf
    for Iv in (0.05, 0.1, 0.3, 1.0, 3.0, 10.0):
        net_ch.I = Iv
        g_th = np.array([Iv / phi_edge(Iv, kc[e], gmc, cc[e]) for e in range(3)])
        for g0 in (g_th * 0.3, np.exp(rng.normal(0, 0.7, 3))):
            _, G = net_ch.run(g0, 500, npts=10)
            max_err = max(max_err, float(np.max(np.abs(G[:, -1] - g_th) / g_th)))
        min_lam = min(min_lam, float(np.linalg.eigvalsh(
            hessF_numeric(net_ch, g_th)).min()))
    out["neumann"]["chain_gamma_lt1"] = dict(
        max_rel_err=float(max_err), min_eig=float(min_lam), n_I=6)
    # losango: interior simetrico e SELA (1 autovalor negativo), faces estaveis
    lo = [(0, 1), (0, 2), (1, 3), (2, 3)]
    net_lo = Net(4, lo, 0, 3, mode="neumann", I=1.0, k=1.0, gamma=0.5, c=0.1)
    g_sym = float(brentq(lambda x: net_lo.gradF(np.full(4, x))[0], 1e-3, 50.0,
                         xtol=1e-14, rtol=8.9e-16))
    ev_int = np.linalg.eigvalsh(hessF_numeric(net_lo, np.full(4, g_sym)))
    g_face = 1.0 / phi_edge(1.0, 1.0, 0.5, 0.1)
    face_err = 0.0
    for pair in ((0, 2), (1, 3)):
        g0 = np.full(4, 1e-6); g0[list(pair)] = 0.4
        net_lo.I = 1.0
        _, G = net_lo.run(g0, 500, npts=10)
        exp = np.zeros(4); exp[list(pair)] = g_face
        face_err = max(face_err, float(np.max(np.abs(G[:, -1] - exp) / g_face)))
    H_face = hessF_numeric(net_lo, np.array([g_face, 0.0, g_face, 0.0]))[np.ix_([0, 2], [0, 2])]
    out["neumann"]["diamond_gamma_lt1"] = dict(
        g_interior=g_sym, eig_interior=[float(x) for x in ev_int],
        n_neg_interior=int(np.sum(ev_int < -1e-6)),
        g_face_theory=float(g_face),
        max_rel_err_face=face_err,
        eig_face_min=float(np.linalg.eigvalsh(H_face).min()))
    # Thevenin gamma >= 1: sem dobra, limiar Ec = sum sqrt(c+k) (γ=1) / sum sqrt(c)
    out["neumann"]["thevenin_gamma_ge1"] = {}
    for g3 in (1.0, 1.5, 2.0):
        kv3 = np.array([1.0, 2.0, 0.5]); cv3 = np.array([0.3, 0.2, 0.4])
        Ec3 = float(np.sum([np.sqrt(c + k) if g3 == 1.0 else np.sqrt(c)
                            for k, c in zip(kv3, cv3)]))
        E3 = 1.2 * Ec3
        Ith = float(brentq(lambda I: I + sum(phi_edge(I, float(k), g3, float(c))
                                             for k, c in zip(kv3, cv3)) - E3,
                           1e-12, max(E3, 1.0) * 10, xtol=1e-14, rtol=8.9e-16))
        g_th3 = np.array([Ith / phi_edge(Ith, kv3[e], g3, cv3[e]) for e in range(3)])
        net3 = Net(4, chain, 0, 3, mode="thevenin", E=E3, gs=1.0,
                   k=kv3, gamma=g3, c=cv3)
        errs3 = []
        for g0 in (g_th3 * 0.2, np.exp(rng.normal(0, 0.7, 3))):
            _, G = net3.run(g0, 600, npts=10)
            errs3.append(float(np.max(np.abs(G[:, -1] - g_th3) / g_th3)))
        lam3 = float(np.linalg.eigvalsh(hessF_numeric(net3, g_th3)).min())
        net3b = Net(4, chain, 0, 3, mode="thevenin", E=0.8 * Ec3, gs=1.0,
                    k=kv3, gamma=g3, c=cv3)
        _, Gb = net3b.run(np.full(3, 1.0), 600, npts=10)
        # γ=1: limite critico fechado I_c = (E_c' - E_c)/gs (E_c' = Σ√(c+k) aqui)
        I_cf = (E3 - Ec3) if g3 == 1.0 else None
        out["neumann"]["thevenin_gamma_ge1"][f"g{g3}"] = dict(
            E_c=Ec3, E=E3, I_unique=Ith,
            rel_err_g_plus=max(errs3), eig_min=lam3,
            g_max_below=float(Gb[:, -1].max()),
            I_cf_rel_err=(abs(Ith - I_cf) / Ith if I_cf is not None else None))
    print("sec13 (a)+(b) ok")

    # ================= (c) BACIAS DE ATRACAO (§1.6) =================
    # hetero_trap com E = 1.15 E_c: grade 12x12 (x = g0 no caminho otimo,
    # y = g0 no resto); exatamente 2 atraidores (ext e ramo I+), F monotone,
    # pares CI com o MESMO F(0) em bacias diferentes, sela I- separa +/-eps.
    edges_b, n_b, t_b = graphs["het_trap"][0], graphs["het_trap"][1], graphs["het_trap"][2]
    kv_b = np.asarray(graphs["het_trap"][3], float)
    gv_b = np.asarray(graphs["het_trap"][4], float)
    cv_b = np.asarray(graphs["het_trap"][5], float)
    m_b = len(edges_b)
    paths_b = _simple_paths(edges_b, 0, t_b)
    Ecs_b = {tuple(P): fold_het_threshold(kv_b[P], gv_b[P], cv_b[P], 1.0) for P in paths_b}
    Pstar_b, (Is_b, Ec_b) = min(Ecs_b.items(), key=lambda it: it[1][1])
    Pidx_b = list(Pstar_b)
    E_b = 1.15 * Ec_b
    Im_b, Ip_b = fold_het_branches(E_b, kv_b[Pidx_b], gv_b[Pidx_b], cv_b[Pidx_b], 1.0)

    def _branch_b(Iv, P=Pidx_b):
        g = np.zeros(m_b)
        for e in P:
            g[e] = Iv / phi_edge(Iv, kv_b[e], gv_b[e], cv_b[e])
        return g

    net_b = Net(n_b, edges_b, 0, t_b, mode="thevenin", E=E_b, gs=1.0,
                k=kv_b, gamma=gv_b, c=cv_b)
    gm_b, gp_b = _branch_b(Im_b), _branch_b(Ip_b)

    def _label(gf):
        if gf.max() < 1e-5:
            return "ext"
        alive = set(np.where(gf > 1e-3)[0].tolist())
        return "B" if alive == set(Pidx_b) else "other"

    # sela I-: +eps -> I+, -eps -> extincao (separatriz local)
    blk_b = np.ix_(Pidx_b, Pidx_b)
    H_m = hessF_numeric(net_b, gm_b)[blk_b]
    ev_m, evec_m = np.linalg.eigh(H_m)
    u3 = evec_m[:, 0]; u = np.zeros(m_b); u[Pidx_b] = u3
    sc = 1e-3 * np.linalg.norm(gm_b) / np.linalg.norm(u3)
    lab_p = _label(net_b.run(gm_b + sc * u, 300, npts=15)[1][:, -1])
    lab_m = _label(net_b.run(gm_b - sc * u, 300, npts=15)[1][:, -1])
    # teoria na dobra (singularidade): 1 autovalor nulo, grad ~ 0
    net_fold = Net(n_b, edges_b, 0, t_b, mode="thevenin", E=Ec_b, gs=1.0,
                   k=kv_b, gamma=gv_b, c=cv_b)
    g_star_b = _branch_b(Is_b)
    eig_f_b = np.linalg.eigvalsh(hessF_numeric(net_fold, g_star_b)[blk_b])
    # grade de bacias 12x12
    NX, NY = 12, 12
    xs_b = np.logspace(-1.3, 0.7, NX)
    ys_b = np.logspace(-1.3, 0.7, NY)
    LAB = np.empty((NX, NY), dtype="<U4")
    F0 = np.zeros((NX, NY)); LB = np.zeros((NX, NY), int)
    max_dF = 0.0; g_fin_B = []
    for i, x in enumerate(xs_b):
        for j, y in enumerate(ys_b):
            g0 = np.full(m_b, y); g0[Pidx_b] = x
            _, G, Fs = net_b.run(g0, 300, npts=15, return_F=True)
            gf = G[:, -1]
            max_dF = max(max_dF, float(np.max(np.diff(Fs))))
            F0[i, j] = net_b.F(g0)
            lb = _label(gf)
            LAB[i, j] = {"ext": ".", "B": "B"}.get(lb, "?")
            LB[i, j] = {"ext": 0, "B": 1}.get(lb, 2)
            if lb == "B":
                g_fin_B.append(gf)
    rel_fin = float(max(np.max(np.abs(g[Pidx_b] - gp_b[Pidx_b]) / gp_b[Pidx_b])
                        for g in g_fin_B)) if g_fin_B else np.nan
    # pares de CI com F(0) quase igual e bacia diferente
    same_F = min(abs(F0[a] - F0[b]) for a in np.ndindex(LB.shape)
                 for b in np.ndindex(LB.shape) if LB[a] != LB[b] and LB[a] < 2 and LB[b] < 2)
    F_range = float(F0.max() - F0.min())
    n_labels = {k: int(np.sum(LAB == k)) for k in (".", "B", "?")}

    # --- figura 8: mapa de bacias (x = g0 no caminho, y = g0 no resto) ---
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    Z = np.zeros((NX, NY, 3))
    for i in range(NX):
        for j in range(NY):
            Z[i, j] = (0.87, 0.87, 0.87) if LB[i, j] == 0 else (
                (0.12, 0.47, 0.71) if LB[i, j] == 1 else (1.0, 0.6, 0.0))
    im = ax.imshow(Z, origin="lower", aspect="auto",
                   extent=[np.log10(ys_b[0]), np.log10(ys_b[-1]),
                           np.log10(xs_b[0]), np.log10(xs_b[-1])])
    ax.set_xlabel(r"$\log_{10}\,g_0$ (arestas do caminho ótimo)")
    ax.set_ylabel(r"$\log_{10}\,g_0$ (demais arestas)")
    ax.set_title("Bacias de atração (§1.6): $E=1.15E_c$ · hetero_trap")
    # separatrizes: I- (ramo estavel) e I+ (limiar da sela)
    for Iv, ls in ((Im_b, "-"), (Ip_b, "--")):
        gv_line = _branch_b(Iv)[Pidx_b][0]
        ax.axvline(np.log10(gv_line), color="k", lw=1.0, ls=ls)
    # legenda manual
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(fc="#1f77b4", label="ramo ativo $I^+$ (B)"),
                       Patch(fc="#dddddd", label="extinção"),
                       Patch(fc=(1.0, 0.6, 0.0), label="outros")],
              loc="upper right", fontsize=8, framealpha=0.9)
    fig.tight_layout()
    for ext in ("png", "svg", "pdf"):
        fig.savefig(FIG + f"fig8_basins.{ext}", dpi=200)
    plt.close(fig)

    out["basins"] = dict(
        E_c=Ec_b, E=E_b, E_over_Ec=E_b / Ec_b, I_minus=Im_b, I_plus=Ip_b,
        n_grid=NX * NY, n_labels=n_labels,
        max_rel_err_final_B=rel_fin, max_dF_trajectory=float(max_dF),
        same_F0_diff_basin_abs=float(same_F), F0_range=F_range,
        same_F0_over_range=float(same_F) / F_range,
        saddle_eig=[float(x) for x in ev_m],
        saddle_split=[lab_p, lab_m],
        fold_min_abs_eig=float(np.min(np.abs(eig_f_b))),
        fig="fig8_basins.png")
    RES["sec13"] = out
    print("test_sec13 ok")
    return out


# ----------------------------------------------------------------- F2-4 Gibbs/Kramers (chave gibbs)
def _Fprime(g, E, gs, k, gam, c=0.0):
    """F'(g) = -dphi^2 + c + k g^(gamma-1) (m=1 Thevenin, dphi = E gs/(g+gs))."""
    return -(E * gs / (g + gs)) ** 2 + c + k * g ** (gam - 1.0)


def F_of_g(g, E, gs, k, gam, c=0.0):
    """F(g) = E^2 gs^2/(g+gs) + c g + k g^gamma/gamma (grad flow de g)."""
    return E ** 2 * gs ** 2 / (g + gs) + c * g + k * g ** gam / gam


def F_log(g, E, gs, k, gam, c=0.0):
    """Expoente canônico ln[ g^2 pi(g) ] = -beta * Fl(g) (up to const).

    Lei estacionária CORRIGIDA de §4.2: pi(g) ∝ g^{-2} exp(-beta Fl(g)) com
    Fl(g) = ∫_0^g F'(w)/w dw = E^2 ln(g/(g+gs)) + E^2 gs/g + c ln g
            + k g^(gamma-1)/(gamma-1).

    (O g^{-1} e^{-beta F} da versão anterior não satisfaz a equação de
    Fokker-Planck de §4.1: o fluxo J não é constante. Ver §4.2.)"""
    return (E ** 2 * np.log((g + gs) / g) - E ** 2 * gs / (g + gs)
            + c * np.log(g) + k * g ** (gam - 1.0) / (gam - 1.0))


def u_drift(u, E, gs, k, gam, c, tau, sig):
    """drift de u = log g no Itô de §4.1: (dphi^2 - c - k g^(g-1))/tau - sig^2/2."""
    g = np.exp(np.maximum(u, -100.0))      # evita underflow -> inf no k g^(g-1)
    return -_Fprime(g, E, gs, k, gam, c) / tau - 0.5 * sig ** 2


def u_pi(u, E, gs, k, gam, c, tau, sig):
    """pi_u(u) ∝ exp(-beta Fl(e^u) - u) com beta = 2/(tau sig^2); norm. por trapz."""
    ln_p = -2.0 * F_log(np.exp(u), E, gs, k, gam, c) / (tau * sig ** 2) - u
    p = np.exp(ln_p - np.max(ln_p))
    z = float(np.sum(0.5 * (p[1:] + p[:-1]) * np.diff(u)))
    return p / z if z > 0 else p


def simulate_em_u(u0, n, dt, E, gs, k, gam, c, tau, sig, seed=0, burn=0):
    """Euler-Maruyama de du = u_drift dt + sig dW (§4.1). Retorna u (burn descartado)."""
    rng = np.random.default_rng(seed)
    u = np.empty(n + burn)
    u[0] = u0
    sq = sig * np.sqrt(dt)
    for j in range(n + burn - 1):
        u[j + 1] = u[j] + u_drift(u[j], E, gs, k, gam, c, tau, sig) * dt \
                   + sq * rng.standard_normal()
    return u[burn:]


def test_gibbs():
    """F2-4 (§4.2): lei estacionária de Gibbs corrigida + Kramers na dobra.

    (a) gamma > 1, sigma fraco: EM em u vs pi(g) ∝ g^{-2} e^{-beta Fl(g)} com
        Fl = ∫ F'/g (forma CORRIGIDA — a do doc g^{-1}e^{-beta F} nao satisfaz
        Fokker-Planck de §4.1): KS pequeno na corrigida, KS grande na do doc.
    (b) gamma < 1 na dobra (E = 1.05 E_c): tempo de escape do ramo interior
        (bem g+) sobre a barreira segue Kramers: ln(tau) linear em 1/sigma^2
        (R^2 > 0,99) com inclinação 2 ΔFl/tau^2 (ΔFl = Fl(sela) − Fl(min)).
    """
    out = {}

    # --- (a) Gibbs normalizável (gamma > 1) --------------------------------
    E, gs, k, gam, c, tau = 1.0, 1.0, 1.0, 2.0, 0.0, 1.0
    sig = 0.7
    beta = 2.0 / (tau * sig ** 2)
    dt, n, burn = 0.01, 60000, 10000
    u = simulate_em_u(0.0, n, dt, E, gs, k, gam, c, tau, sig, seed=7, burn=burn)

    grid = np.linspace(u.min() - 4.0, u.max() + 4.0, 4000)
    dx = np.diff(grid)

    def _cdf_from(lnp):
        p = np.exp(lnp - np.max(lnp))
        z = float(np.sum(0.5 * (p[1:] + p[:-1]) * dx))
        c = np.concatenate([[0.0], np.cumsum(0.5 * (p[1:] + p[:-1]) * dx)])
        return c / c[-1]

    Femp = np.sort(np.searchsorted(np.sort(u), grid, side="right")) / n
    # lei corrigida: ln pi_u = -beta Fl(e^u) - u
    ks_corr = float(np.max(np.abs(Femp - _cdf_from(
        -beta * F_log(np.exp(grid), E, gs, k, gam, c) - grid))))
    # forma do doc: pi_u ∝ exp(-beta F(e^u))  (pi_g ∝ g^{-1} e^{-beta F})
    ks_doc = float(np.max(np.abs(Femp - _cdf_from(
        -beta * F_of_g(np.exp(grid), E, gs, k, gam, c)))))
    # recorrencia: drift de u em g->0 e (E^2 - c)/tau - sigma^2/2 > 0
    b_left = (E ** 2 - c) / tau - 0.5 * sig ** 2
    out["stationary"] = dict(mode="gamma>1", gamma=gam, sigma=sig, beta=beta,
                             n=n, dt=dt, ks_corrected=ks_corr, ks_doc=ks_doc,
                             drift_u_at_g0=b_left,
                             sigma_crit=float(np.sqrt(2.0 * (E ** 2 - c) / tau)))
    RES["gibbs"] = out
    print("test_gibbs (a) ok")

    # --- (b) Kramers na dobra (gamma < 1): escape do ramo interior ---------
    gam, gs, k, c, tau = 0.5, 1.0, 1.0, 0.0, 1.0
    Ec = 2.0 / (1.0 + gam) * np.sqrt(k) * (gs * (1.0 - gam) / (1.0 + gam)) ** ((gam - 1.0) / 2.0)
    E = 1.05 * Ec
    sigmas = np.array([0.22, 0.25, 0.28, 0.31, 0.34, 0.37, 0.40])
    M, dt_k, tmax = 150, 0.01, 5000.0
    u_ext = np.log(1e-6)

    def _barrier(s):
        """Pontos g_A (sela) e g_B (min interior) com F'(g) = -tau s^2/2."""
        tgt = -tau * s ** 2 / 2.0
        gl = np.logspace(-4, 1, 3000)
        fp = np.array([_Fprime(g, E, gs, k, gam, c) - tgt for g in gl])
        sgn = np.where(np.diff(np.sign(fp)) != 0)[0]
        roots = [brentq(lambda g: _Fprime(g, E, gs, k, gam, c) - tgt, gl[i], gl[i + 1])
                 for i in sgn]
        return roots[0], roots[-1]           # g_A < g_B

    rows = []
    for s in sigmas:
        gA, gB = _barrier(s)
        uA, uB = np.log(gA), np.log(gB)
        rng = np.random.default_rng(1000 + int(1000 * s))
        u = np.full(M, uB)
        sq = s * np.sqrt(dt_k)
        tpa = np.full(M, np.nan)            # 1a passagem ate g < 1e-6 (nan = censurado)
        tint = np.zeros(M)                  # tempo no ramo interior (u > uA)
        t, nstep = 0.0, int(tmax / dt_k)
        for _ in range(nstep):
            t += dt_k
            alive = np.isnan(tpa)
            u = u + u_drift(u, E, gs, k, gam, c, tau, s) * dt_k \
                 + sq * rng.standard_normal(M)
            tint += np.where(alive & (u > uA), dt_k, 0.0)
            dead = alive & (u < u_ext)
            tpa[dead] = t
            if not dead.any() and not np.isnan(tpa).any():
                break
        esc = ~np.isnan(tpa)
        # tau via MLE exponencial com censura a direita: d / exposicao total
        exposure = np.where(esc, tpa, tmax)
        tau_hat = float(exposure.sum() / max(esc.sum(), 1))
        tau_sem = float(tau_hat / np.sqrt(max(esc.sum(), 1)))
        fl = F_log(np.array([gA, gB]), E, gs, k, gam, c)
        dW = float((fl[0] - fl[1]) / tau + 0.5 * s ** 2 * (uA - uB))
        rows.append(dict(
            sigma=float(s), g_saddle=float(gA), g_min=float(gB),
            n_esc=int(esc.sum()), n_censor=int(M - esc.sum()),
            tau_mean=tau_hat, tau_sem=tau_sem,
            frac_int_mean=float(tint[esc].sum() / tpa[esc].sum()) if esc.any() else np.nan,
            t_int_mean=float(tint[esc].mean()) if esc.any() else np.nan,
            delta_Fl=float(fl[0] - fl[1]),                 # Fl(sela) - Fl(min)
            delta_F_doc=float(F_of_g(gA, E, gs, k, gam, c) - F_of_g(gB, E, gs, k, gam, c)),
            delta_W=dW,                                    # barreira em W = Fl/tau + s^2 u/2
            beta_delta_W=float(2.0 * dW / (tau * s ** 2)),
            slope_pred=float(2.0 * (fl[0] - fl[1]) / tau ** 2)))

    x = np.array([1.0 / r["sigma"] ** 2 for r in rows])
    y = np.log(np.array([r["tau_mean"] for r in rows]))
    ok = np.isfinite(y)

    def _fit(xs, ys):
        A = np.vstack([xs, np.ones(len(xs))]).T
        coef, *_ = np.linalg.lstsq(A, ys, rcond=None)
        yp = A @ coef
        ss_res = float(np.sum((ys - yp) ** 2))
        ss_tot = float(np.sum((ys - ys.mean()) ** 2))
        return float(coef[0]), (1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0)

    # Kramers de fato: ln tau = beta ΔW + const (expoente calculado por σ)
    xk = np.array([r["beta_delta_W"] for r in rows])[ok]
    slope_k, r2_k = _fit(xk, y[ok])
    # aproximação do doc: ln tau linear em 1/sigma^2 (inclinação 2 ΔFl/tau^2)
    slope_tau, r2_tau = _fit(x[ok], y[ok])
    # residencia no ramo interior (medida independente do mesmo Arrhenius);
    # so pontos sem censura: com censura a residencia observada fica truncada
    yi = np.log(np.array([r["t_int_mean"] for r in rows]))
    nc = np.array([r["n_censor"] for r in rows])
    ok_i = np.isfinite(yi) & (nc == 0)
    slope_i, r2_i = _fit(x[ok_i], yi[ok_i])

    zf = np.log(np.array([r["frac_int_mean"] / (1.0 - r["frac_int_mean"]) for r in rows]))
    # odds do ramo interior: teoria ln(k_int/k_esc) = beta ΔW + cte (slope ~ 1)
    cf_k, r2_fk = _fit(xk, zf[ok])
    slope_frac, r2_frac = _fit(x[ok], zf[ok])

    out["kramers"] = dict(
        gamma=gam, E=E, E_c=float(Ec), M=M, dt=dt_k, u_ext=u_ext,
        rows=rows, inv_sigma2=x.tolist(),
        log_tau=y.tolist(),
        slope_kramers=slope_k, r2_kramers=r2_k,          # ln tau vs beta ΔW
        slope_tau=slope_tau, r2_tau=r2_tau,              # ln tau vs 1/sigma^2
        slope_int=slope_i, r2_int=r2_i,                  # ln t_int vs 1/sigma^2
        n_fit_int=int(ok_i.sum()),
        slope_pred_ref=float(rows[len(rows) // 2]["slope_pred"]),
        log_odds_frac=zf.tolist(),
        slope_frac=slope_frac, r2_frac=r2_frac,           # odds vs 1/sigma^2
        slope_frac_kramers=cf_k, r2_frac_kramers=r2_fk)   # odds vs beta ΔW
    RES["gibbs"] = out
    print("test_gibbs ok")


# ----------------------------------------------------------------- Mittag-Leffler E_a(-x)
_ML_CACHE = {}          # alpha -> (K, dps, [1/Gamma(1+a k)])


def ml_neg(alpha, x):
    """E_alpha(-x) para x >= 0 e alpha em (0, 1].

    Backends: alpha = 1 -> exp(-x); alpha = 1/2 -> erfcx(x) (identidade
    E_{1/2}(-x) = e^{x^2} erfc(x)); demais -> serie direta
    sum_k (-x)^k / Gamma(1+alpha k) em precisao adaptativa (mpmath).

    Duas armadilhas evitadas (verificado em 2026-12-18):
      1. alpha como float: 1 + alpha*k erra o argumento de Gamma em ~1e-15 e o
         erro relativo (psi * erro) vezes o pico da serie (~e^{x^{1/alpha}})
         inviabiliza a soma (alpha=0.3, x=3 dao -24.8 em vez de +0.212).
         Solucao: alpha decimal exato, mp.mpf('0.3').
      2. x^k e Gamma separados em float64 explodem (inf/inf) para x grande.
         Solucao: termos em mp com corte adaptativo apos o pico.
    Validado contra erfcx (alpha=1/2), a assintotica
    E_a(-x) ~ sum (-1)^{k-1} x^{-k}/Gamma(1-ak) e pela monotonia/positividade
    de E_alpha em grade (2026-12-18).
    """
    if x <= 0.0:
        return 1.0
    if alpha >= 1.0:
        return float(np.exp(-x))
    if abs(alpha - 0.5) < 1e-12:
        return float(erfcx(x))
    import mpmath as mp
    # estimativas em float (so para escolher K e a precisao)
    K0 = int(10.0 * x ** (1.0 / alpha)) + 200
    ks = np.arange(1, K0)
    lt = ks * np.log(x) - gammaln(1.0 + alpha * ks)
    lmax = float(lt.max())
    dps = max(30, int(lmax / np.log(10.0)) + 25)
    need = lmax - (dps + 15) * np.log(10.0)
    post = np.nonzero((lt <= need) & (np.arange(len(lt)) > int(np.argmax(lt))))[0]
    K = int(post[0]) + 1 if len(post) else K0      # soma em k = 0..K
    key = repr(alpha)
    hit = _ML_CACHE.get(key)
    if hit is None or K > hit[0] or dps > hit[1]:
        Kc = max(K, hit[0] if hit else 0)
        dc = max(dps, hit[1] if hit else 0)
        with mp.workdps(dc):
            am = mp.mpf(repr(alpha))               # decimal exato
            inv = [1 / mp.gamma(1 + am * k) for k in range(Kc + 1)]
        _ML_CACHE[key] = (Kc, dc, inv)
    Kc, dc, inv = _ML_CACHE[key]
    with mp.workdps(dc):
        xm = mp.mpf(x)                             # double exato
        s, p = mp.mpf(0), mp.mpf(1)
        for k in range(K + 1):
            if k:
                p = -p * xm
            s += p * inv[k]
        return float(s)


# ----------------------------------------------------------------- Proposicao 6 (chave frac) memoria fracionaria (Caputo, L1)
def caputo_L1(f, y0, T, N, alpha):
    h = T / N
    t = np.linspace(0, T, N + 1)
    y = np.zeros((N + 1, len(y0))); y[0] = y0
    fv = np.zeros_like(y); fv[0] = f(y0)
    b = np.arange(1, N + 2) ** (1 - alpha) - np.arange(0, N + 1) ** (1 - alpha)   # b_j = (j+1)^(1-a) - j^(1-a)
    from math import gamma as Gam
    c0 = h ** (-alpha) / Gam(2 - alpha)
    for n in range(1, N + 1):
        dy = y[1:n] - y[0:n - 1]                  # dy[i] = y_{i+1}-y_i
        hist = (b[1:n][:, None] * dy[::-1]).sum(axis=0) if n > 1 else np.zeros(len(y0))
        y[n] = y[n - 1] - hist + fv[n - 1] / c0
        y[n] = np.maximum(y[n], 1e-12)
        fv[n] = f(y[n])
    return t, y


def test_fractional():
    # Configuracao descrita na Prop. 6 do artigo: losango, Neumann, gamma=2, esquema L1
    edges = [(0, 1), (0, 2), (1, 3), (2, 3)]     # losango, beta1 = 1
    n, m = 4, 4
    net = Net(n, edges, 0, 3, mode="neumann", I=1.0, k=1.0, gamma=2.0)
    gstar = net.minimizer(np.ones(m))
    f = lambda g: g * (net.dphi(g) ** 2 - net.k * g)
    g0 = np.full(m, 0.9)
    out = {}
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.9))
    for a in (1.0, 0.9, 0.7, 0.5):
        N = 600
        T = 120.0
        if a == 1.0:
            tt, G = net.run(g0, T, npts=N + 1)
            G = G.T
        else:
            tt, G = caputo_L1(f, g0, T, N, a)
        err = np.linalg.norm(G - gstar, axis=1)
        Fs = np.array([net.F(G[i]) for i in range(len(tt))])
        ax[0].loglog(tt[1:], err[1:], label=f"alpha={a}")
        ax[1].semilogx(tt[1:], Fs[1:] - Fs.min() + 1e-14, label=f"alpha={a}")
        i0, i1 = int(0.3 * N), int(0.95 * N)
        sl = np.polyfit(np.log(tt[i0:i1]), np.log(err[i0:i1] + 1e-300), 1)[0] if a < 1 else None
        out[str(a)] = dict(F_monotone=bool(np.all(np.diff(Fs) <= 1e-10)),
                           max_dF=float(np.max(np.diff(Fs))),
                           late_slope=None if sl is None else float(sl),
                           min_g=float(G.min()))
    ax[0].set_xlabel("t"); ax[0].set_ylabel(r"$\|g-g^*\|$"); ax[0].set_title("relaxacao: exponencial (a=1) x lei de potencia (a<1)")
    ax[1].set_xlabel("t"); ax[1].set_title("F(t) - F_min (nao crescente)")
    ax[1].set_yscale("log")
    ax[0].legend(); plt.tight_layout(); plt.savefig(FIG + "fig5_fractional.png"); plt.savefig(FIG + "fig5_fractional.svg", format="svg"); plt.savefig(FIG + "fig5_fractional.pdf", metadata={"CreationDate": None}); plt.close()
    # --- Prop. 2.2 (F2-2): energia modal exata do fluxo linearizado --------
    # tau^a D^a eps = -Mg H eps com Mg = diag(g*). Mg H e semelhante a
    # Mg^(1/2) H Mg^(1/2) > 0 -> autovalores reais positivos; os autovetores de
    # autovalores distintos sao H-ortogonais (lemma da prova): de
    # H v_i = l_i Mg^{-1} v_i segue v_i^T H v_j = l_j v_i^T Mg^{-1} v_j =
    # l_i v_i^T Mg^{-1} v_j, logo (l_i - l_j) v_i^T Mg^{-1} v_j = 0.
    Hm = hessF_numeric(net, gstar); Hm = (Hm + Hm.T) / 2.0
    Mg = np.diag(gstar)
    wv, Vv = np.linalg.eig(Mg @ Hm)
    if np.iscomplexobj(Vv):
        assert np.max(np.abs(Vv.imag)) < 1e-8 and np.max(np.abs(wv.imag)) < 1e-8, \
            "autovalores de Mg H devem ser reais"
        wv, Vv = wv.real, Vv.real
    assert np.min(wv) > 0.0, "autovalores de Mg H devem ser positivos"
    ord_ = np.argsort(wv); wv, Vv = wv[ord_], Vv[:, ord_]
    grp = np.zeros(len(wv), dtype=int)
    for i in range(1, len(wv)):
        grp[i] = grp[i - 1] if abs(wv[i] - wv[i - 1]) <= 1e-8 * max(1.0, abs(wv[i])) \
            else grp[i - 1] + 1
    # (a) lemma: autovetores de grupos distintos sao H-ortogonais (sem GS)
    cross = 0.0
    for i in range(len(wv)):
        for j in range(i + 1, len(wv)):
            if grp[i] != grp[j]:
                vi, vj = Vv[:, i], Vv[:, j]
                cross = max(cross, abs(vi @ Hm @ vj) /
                            (np.sqrt(abs(vi @ Hm @ vi)) * np.sqrt(abs(vj @ Hm @ vj))))
    # (b) base H-ortonormal (GS intra-bloco) e coeficientes do modo
    B = []
    for j in range(len(wv)):
        w = Vv[:, j].astype(float).copy()
        for b in B:
            w -= (b @ Hm @ w) * b
        B.append(w / np.sqrt(w @ Hm @ w))
    basis_err = max((abs(B[i] @ Hm @ B[j])
                     for i in range(len(B)) for j in range(i + 1, len(B))), default=0.0)
    eps0 = np.cos(np.arange(1, m + 1))              # condicao inicial generica
    cvec = np.array([b @ Hm @ eps0 for b in B])
    # (c) energia modal F(t) - F* = 1/2 sum_i c_i^2 E_a(-l_i t^a)^2  (Prop. 2.2)
    tm = np.linspace(0.0, 120.0, 61)
    modal_out = {}
    for a_ in (1.0, 0.9, 0.7, 0.5):
        Eg = {int(g): np.array([ml_neg(a_, float(wv[grp == g].mean()) * t ** a_)
                                for t in tm]) for g in np.unique(grp)}
        Cmat = np.array([cvec[i] * Eg[int(grp[i])] for i in range(len(wv))])
        eps_t = np.array(B).T @ Cmat
        Fdir = 0.5 * np.einsum("ij,ij->j", eps_t, Hm @ eps_t)
        Fmod = 0.5 * np.sum(Cmat ** 2, axis=0)      # base H-ortonormal -> soma de quadrados
        dF = np.diff(Fmod)
        i0, i1 = int(0.5 * len(tm)), int(0.95 * len(tm))
        sl = np.polyfit(np.log(tm[i0:i1]), np.log(Fmod[i0:i1] + 1e-300), 1)[0] if a_ < 1 else None
        modal_out[str(a_)] = dict(
            F_modal_monotone=bool(np.all(dF <= 1e-10)), max_dF_modal=float(dF.max()),
            E_alpha_monotone=bool(all(np.all(np.diff(Eg[g]) <= 1e-10) for g in Eg)),
            E_alpha_min=float(min(Eg[g].min() for g in Eg)),
            modal_late_slope=None if sl is None else float(sl),
            modal_vs_direct_err=float(np.max(np.abs(Fdir - Fmod))))
    out["prop22"] = dict(lemma_cross_err=float(cross), basis_err=float(basis_err),
                         lambdas=wv.tolist(), n_modes=len(wv), alphas=modal_out)

    RES["fractional"] = out


# ----------------------------------------------------------------- F2-3 (chave hopf) acoplamento de Casimir
def test_casimir_hopf():
    """F2-3: dois modelos de acoplamento Casimir e seus destinos lineares.

    Modelo A (Onsager L = S + A, secao 3.2 do doc de teoria aberto):
        tau * dg = -(D(g) + Omega*A) grad F(g),  A^T = -A
    garante Fdot = -(1/tau) gradF^T D gradF <= 0 e nao altera os estacionarios.
    TEOREMA: os autovalores de (D + Omega A)H sao os de
    S + Omega*B com S = H^(1/2) D H^(1/2) > 0 e B = H^(1/2) A H^(1/2) antisimetrica,
    logo Re lambda > 0 para (D+Omega A)H -- o sistema -(D+Omega A)H e estavel para
    TODO Omega e TODO m: sem Hopf dentro do framework de Onsager.

    Modelo B (fora de S >= 0; secao 3.3):
        tau * dg = -(I - Omega*J) D grad F(g)
    quebra Fdot <= 0 (parte simetrica D - (Omega/2)[J,D] nao e sempre definida).
    Em m = 2: tr = tr(DH) - Omega tr(JDH), det = (1+Omega^2) detD detH > 0, entao o
    sistema e estavel sse tr > 0 -> HOPF EXATO em Omega_c = tr(DH)/tr(JDH)
    (quando tr(JDH) > 0; simetria (d1=d2 ou H12=0) zera tr(JDH) e nao ha Hopf).
    """
    rng = np.random.default_rng(20261214)
    Ws = np.linspace(0.0, 50.0, 101)
    out = {"Omega_grid": Ws.tolist(),
           "model_A": "(D + Omega*A) gradF, A^T=-A  [Onsager, Fdot<=0]",
           "model_B": "(I - Omega*J) D gradF  [Fdot nao-garantido]"}

    def _scan_A(net, mm):
        gstar = net.minimizer(np.ones(mm))
        H = hessF_numeric(net, gstar)
        D = np.diag(gstar)
        R = rng.normal(size=(mm, mm)); A = (R - R.T) / 2.0
        max_re = [float(np.linalg.eigvals(-(D + w * A) @ H).real.max()) for w in Ws]
        return dict(gstar=gstar.tolist(), H_eig=np.linalg.eigvalsh(H).tolist(),
                    max_re=max_re, max_re_global=float(max(max_re)),
                    stable_all_omega=bool(max(max_re) < 0.0))

    # --- Modelo A: m = 2 (paralelos) e m = 4 (losango) ---
    out["A_m2_paralelos"] = _scan_A(
        Net(2, [(0, 1), (0, 1)], 0, 1, mode="neumann", I=1.0, k=1.0, gamma=2.0), 2)
    out["A_m4_losango"] = _scan_A(
        Net(4, [(0, 1), (0, 2), (1, 3), (2, 3)], 0, 3, mode="neumann", I=1.0, k=1.0, gamma=2.0), 4)

    # --- Modelo B: m = 2 assimetrico (k1 != k2) -> Hopf em Omega_c ---
    J2 = np.array([[0., -1.], [1., 0.]])
    netB = Net(2, [(0, 1), (0, 1)], 0, 1, mode="neumann", I=1.0, k=[1.0, 2.0], gamma=2.0)
    gB = netB.minimizer(np.ones(2))
    HB = hessF_numeric(netB, gB); DB = np.diag(gB)
    trDH = float(np.trace(DB @ HB)); trJDH = float(np.trace(J2 @ DB @ HB))
    min_re = [float(np.linalg.eigvals((np.eye(2) - w * J2) @ DB @ HB).real.min()) for w in Ws]
    wc_pred = trDH / trJDH if trJDH > 1e-12 else None
    wc_num, re_at_wc = None, None
    if wc_pred:
        re_at_wc = float(np.linalg.eigvals((np.eye(2) - wc_pred * J2) @ DB @ HB).real.min())
        for i in range(len(Ws) - 1):          # interpolacao linear do cruzamento
            if min_re[i] > 0.0 >= min_re[i + 1]:
                w0, w1, f0, f1 = Ws[i], Ws[i + 1], min_re[i], min_re[i + 1]
                wc_num = float(w0 - f0 * (w1 - w0) / (f1 - f0))
                break
    out["B_m2_assimetrico"] = dict(
        gstar=gB.tolist(), H_eig=np.linalg.eigvalsh(HB).tolist(),
        tr_DH=trDH, tr_JDH=trJDH, min_re=min_re,
        omega_c_pred=wc_pred, omega_c_num=wc_num,
        abs_err_omega_c=(abs(wc_num - wc_pred) if wc_pred and wc_num else None),
        re_at_omega_c=re_at_wc,
        stable_below_omega_c=bool(wc_pred is None or min_re[0] > 0.0),
        unstable_above_omega_c=bool(wc_pred is not None and min_re[-1] < 0.0))

    # --- Secao 3.4: caso fracionario (Matignon) — Omega_c(alpha) do modelo B ---
    # D^alpha x = L x estavel sse |arg lambda_i(L)| > alpha*pi/2 (Matignon).
    # L = -(I - Omega J) D H (tau = 1): com Re mu > 0 temos |arg(-mu)| > pi/2
    # > alpha*pi/2 -> estavel para TODO alpha; pos-Hopf (Re mu < 0) a
    # instabilidade fracionaria exige |arg(-mu)| <= alpha*pi/2, so alcancavel
    # para alpha > alpha_min (o fracionario ADIA o Hopf; ver §3.4).
    def _margem(w, al):
        mu = np.linalg.eigvals((np.eye(2) - w * J2) @ DB @ HB)
        return float(np.min(np.abs(np.angle(-mu)) - al * np.pi / 2.0))

    def _omega_c_frac(al, wmax=1.0e7, it=90):
        """Omega_c(alpha) por bissecao; None = estavel para todo Omega."""
        if _margem(wmax, al) > 0.0:
            return None
        lo, hi = 0.0, wmax
        for _ in range(it):
            mid = 0.5 * (lo + hi)
            if _margem(mid, al) > 0.0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    alphas = [0.50, 0.70, 0.80, 0.85, 0.90, 0.95, 1.00]
    wcs = {a: _omega_c_frac(a) for a in alphas}
    # alpha_min: limiar alem do qual o modelo B NUNCA instabiliza (bis em alpha)
    lo_a, hi_a = 0.0, 1.0
    for _ in range(90):
        mid = 0.5 * (lo_a + hi_a)
        if _margem(1.0e7, mid) > 0.0:
            lo_a = mid
        else:
            hi_a = mid
    alpha_min = 0.5 * (lo_a + hi_a)
    # forma fechada: lambda/Omega -> eig(J D H), alpha_min = (2/pi) arctan(Im/Re)
    evJDH = np.linalg.eigvals(J2 @ DB @ HB)
    alpha_min_closed = ((2.0 / np.pi) * np.arctan(abs(evJDH[0].imag) / evJDH[0].real)
                        if evJDH[0].real > 0.0 else 0.0)
    # cruzamento independente: raizes s^alpha = lambda (ramo principal) vs Matignon
    cross_bad = 0
    for al in (0.6, 0.9, 1.0):
        for w in (0.0, 5.0, 20.0, 60.0):
            for lam in -np.linalg.eigvals((np.eye(2) - w * J2) @ DB @ HB):
                th = abs(np.angle(lam))
                # Re(s) < 0 com s = lam^(1/a) no ramo principal (th < a*pi)
                root_stable = True if th >= al * np.pi else bool(np.cos(th / al) < 0.0)
                if root_stable != bool(th > al * np.pi / 2.0):
                    cross_bad += 1
    # modelo A no fracionario: Re lambda < 0 => |arg| > pi/2 > alpha*pi/2
    rngA = np.random.default_rng(31415)
    min_ang_A = np.inf
    for mm, edges in ((2, [(0, 1), (0, 1)]), (4, [(0, 1), (0, 2), (1, 3), (2, 3)])):
        netA = Net(mm, edges, 0, mm - 1, mode="neumann", I=1.0, k=1.0, gamma=2.0)
        gA_ = netA.minimizer(np.ones(mm))
        HA_, DA_ = hessF_numeric(netA, gA_), np.diag(gA_)
        RA = rngA.normal(size=(mm, mm)); AA_ = (RA - RA.T) / 2.0
        for w in Ws:
            lamA = np.linalg.eigvals(-(DA_ + w * AA_) @ HA_)
            min_ang_A = min(min_ang_A, float(np.min(np.abs(np.angle(lamA)))))
    out["matignon"] = dict(
        model="D^alpha x = -(I - Omega J) D H x  [Matignon: |arg lambda| > alpha pi/2]",
        alphas=alphas,
        omega_c_frac_list=[wcs[a] for a in alphas],
        alpha_min=alpha_min, alpha_min_closed=alpha_min_closed,
        alpha_min_relerr=float(abs(alpha_min - alpha_min_closed) / alpha_min_closed),
        omega_c_alpha1=wcs[1.0], omega_c_pred=wc_pred,
        frac_delays_hopf=bool(all(w is None or w >= wc_pred - 1e-9
                                  for w in wcs.values())),
        stable_all_omega_below_alpha_min=bool(
            all(wcs[a] is None for a in alphas if a < alpha_min)),
        model_A_min_margin=float(min_ang_A - np.pi / 2.0),
        crosscheck_root_vs_matignon_bad=int(cross_bad))

    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.9))
    ax = axes[0]
    for key, lab in (("A_m2_paralelos", "m = 2 (paralelos)"),
                     ("A_m4_losango", "m = 4 (losango)")):
        ax.plot(Ws, out[key]["max_re"], "o-", ms=3, label=lab)
    ax.axhline(0.0, color="r", ls="--", lw=1)
    ax.set_xlabel(r"$\Omega$"); ax.set_ylabel(r"$\max \mathrm{Re}\,\lambda$")
    ax.set_title("Modelo A: estavel para todo $\\Omega$"); ax.legend(fontsize=8)
    ax = axes[1]
    ax.plot(Ws, min_re, "s-", ms=3, color="C2", label=r"$\min \mathrm{Re}\,\lambda$")
    ax.axhline(0.0, color="r", ls="--", lw=1)
    if wc_pred:
        ax.axvline(wc_pred, color="k", ls=":", lw=1.2,
                   label=rf"$\Omega_c = {wc_pred:.3f}$")
    ax.set_xlabel(r"$\Omega$"); ax.set_ylabel(r"$\min \mathrm{Re}\,\lambda$")
    ax.set_title("Modelo B: Hopf exato em $\\Omega_c$"); ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG + "fig6_casimir_hopf.png")
    plt.savefig(FIG + "fig6_casimir_hopf.svg", format="svg")
    plt.savefig(FIG + "fig6_casimir_hopf.pdf", metadata={"CreationDate": None})
    plt.close()

    # --- Fig. 7: caso fracionario — margem de Matignon e Omega_c(alpha) ---
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.9))
    ax = axes[0]
    wf = np.linspace(0.0, 60.0, 241)
    for al in alphas:
        ax.plot(wf, [_margem(w, al) for w in wf], label=rf"$\alpha = {al}$")
    ax.axhline(0.0, color="r", ls="--", lw=1)
    ax.set_xlabel(r"$\Omega$")
    ax.set_ylabel(r"$\min|\arg\lambda| - \alpha\pi/2$")
    ax.set_title("Matignon: margem de estabilidade")
    ax.legend(fontsize=7, ncol=2)
    ax = axes[1]
    fin = [(a, w) for a, w in wcs.items() if w is not None]
    ax.plot([a for a, _ in fin], [w for _, w in fin], "o-", color="C3",
            label=r"$\Omega_c(\alpha)$")
    ax.axvline(alpha_min, color="k", ls=":", lw=1.2,
               label=rf"$\alpha_{{min}} = {alpha_min:.3f}$")
    if wc_pred:
        ax.axhline(wc_pred, color="C2", ls="--", lw=1,
                   label=rf"$\Omega_c(1) = {wc_pred:.3f}$")
    ax.set_xlabel(r"$\alpha$")
    ax.set_ylabel(r"$\Omega_c(\alpha)$")
    ax.set_title("Hopf fracionario: adiamento + limiar")
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG + "fig7_matignon_frac.png")
    plt.savefig(FIG + "fig7_matignon_frac.svg", format="svg")
    plt.savefig(FIG + "fig7_matignon_frac.pdf", metadata={"CreationDate": None})
    plt.close()

    RES["casimir_hopf"] = out
    print("test_casimir_hopf ok")


# ----------------------------------------------------------------- Teorema 4 (chave C) pontos criticos exatos
def test_theorem_C():
    """Teorema 4 do artigo -- pontos criticos exatos (alinhamento de nomenclatura).

    Historicamente esta chave rodava apenas uma rede 4x4 (gamma=2) checando
    convergencia, o que confundia quem lia o script: no artigo o "Teorema 4" e o
    dos pontos criticos -- 4(c) dobra (E_c) e 4(d) transcritical (V_c) --, enquanto
    as chaves A/B/C do codigo correspondem aos Teoremas 1/3/4 do PDF.

    Agora o grupo C verifica de fato o Teorema 4:

      4(c) dobra (1 canal, fonte de Thevenin, gamma<1):
          g_c = gs (1-gamma)/(1+gamma)
          E_c = 2 sqrt(k)/(1+gamma) * [gs (1-gamma)/(1+gamma)]^((gamma-1)/2)
          -> resolucao numerica de F'(g) = F''(g) = 0 (fsolve) comparada a
             formula fechada e ao valor E_c = 1,7548 citado no artigo.
      4(d) transcritical (cadeia Dirichlet, gamma=2, custo linear c):
          V_c = N sqrt(c); abaixo do limiar o canal e podado (g* -> 0),
          acima o equilibrio converge para g* = ((V/N)^2 - c)/k.

    Mantem tambem a checagem original de convergencia do fluxo.
    """
    out = {}

    # --- sanidade: convergencia do fluxo num grafo pequeno (gamma=2) ---
    n, m = 4, 4
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    net = Net(n, edges, 0, 3, mode="neumann", k=1.0, gamma=2.0, E=1.0, gs=1.0, I=1.0)
    rng = np.random.default_rng(0)
    g0 = rng.uniform(0.5, 2.0, m)
    tt, G = net.run(g0, 20, npts=20)
    gstar = net.minimizer(G[:, -1])
    out["max_dist_to_minimizer"] = float(np.max(np.abs(G[:, -1] - gstar)))
    out["n"], out["m"] = n, m

    # --- 4(c) dobra: formula fechada vs. resolucao numerica de F' = F'' = 0 ---
    k, gs, gam = 1.0, 1.0, 0.5
    gc = gs * (1 - gam) / (1 + gam)
    Ec = 2 / (1 + gam) * np.sqrt(k) * gc ** ((gam - 1) / 2)

    def _fold_eqs(x):
        g, E = x
        Fp = -E ** 2 * gs ** 2 / (g + gs) ** 2 + k * g ** (gam - 1)
        Fpp = 2 * E ** 2 * gs ** 2 / (g + gs) ** 3 + k * (gam - 1) * g ** (gam - 2)
        return [Fp, Fpp]

    g_num, E_num = fsolve(_fold_eqs, [gc * 1.2, Ec * 0.8])
    out["fold"] = dict(gamma=gam, k=k, gs=gs, g_c=float(gc), E_c=float(Ec),
                       g_c_num=float(g_num), E_c_num=float(E_num),
                       abs_err_E_c=float(abs(E_num - Ec)),
                       E_c_artigo=1.7548, abs_err_vs_artigo=float(abs(Ec - 1.7548)))

    # --- 4(d) transcritical: V_c = N sqrt(c) verificado pela dinamica ---
    c, kch = 0.25, 1.0
    chain = {}
    for N in (1, 2, 3, 4):
        Vc = float(N * np.sqrt(c))
        edges_ch = [(i, i + 1) for i in range(N)]
        row = dict(Vc=Vc)
        for tag, V in (("below", 0.9 * Vc), ("above", 1.05 * Vc)):
            net_ch = Net(N + 1, edges_ch, 0, N, mode="dirichlet", E=V,
                         k=kch, gamma=2.0, c=c)
            _, Gc = net_ch.run(np.full(N, 0.5), 400, npts=20)
            row["g_num_" + tag] = float(Gc[:, -1].mean())
        row["g_theory_above"] = max(((1.05 * Vc / N) ** 2 - c) / kch, 0.0)
        row["err_above"] = float(abs(row["g_num_above"] - row["g_theory_above"]))
        chain[N] = row
    out["chain"] = chain

    RES["theorem_C"] = out
    print("test_theorem_C ok")


def main(argv=None):
    """Entry point declarado no `pyproject.toml` (`otra = codigo.otra_unified:main`).

    Uso: `otra [A T2 T2G B pitch chain fold foldG foldH foldC gibbs C frac hopf sec13]` — sem argumentos, roda
    todos os grupos de testes e salva `results.json` + figuras.
    """
    which = list(sys.argv[1:] if argv is None else argv) or [
        "A", "T2", "T2G", "B", "pitch", "chain", "fold", "foldG", "foldH", "foldC", "gibbs", "C", "frac", "hopf", "sec13"]
    fn = dict(A=test_theorem_A, T2=test_theorem_2_c0_g2, T2G=test_theorem_2_general,
              B=test_theorem_B, pitch=test_pitchfork,
              chain=test_chain_transcritical, fold=test_fold, frac=test_fractional, C=test_theorem_C,
              foldG=test_fold_general, foldH=test_fold_network_theorem,
              foldC=test_fold_cost, gibbs=test_gibbs,
              hopf=test_casimir_hopf, sec13=test_sec13)
    # Aliases pela numeracao do artigo (ver docstring do modulo)
    alias = {"T1": "A", "2": "T2", "2G": "T2G", "T3": "B", "T4": "C",
             "T4A": "pitch", "T4C": "fold", "T4D": "chain", "P6": "frac",
             "F2-1": "foldG", "F2-1H": "foldH", "F2-1C": "foldC",
             "F2-4": "gibbs", "F2-3": "hopf", "1.3": "sec13", "F2-1S": "sec13"}
    for w in which:
        key = alias.get(w, w)
        if key not in fn:
            raise SystemExit(f"Alvo desconhecido: {w!r}. "
                             f"Chaves: {', '.join(fn)} | aliases: {', '.join(alias)}")
        fn[key]()
        print(w, "ok", flush=True)
    # Salva resultados consolidados (versao do pacote de reproducao)
    with open(RESFILE, "w", encoding="utf-8") as f:
        json.dump(RES, f, indent=1, default=float)
    print(f"Resultados salvos em {RESFILE}")
    print(f"Figuras salvas em {FIGDIR}")


if __name__ == "__main__":
    main()
