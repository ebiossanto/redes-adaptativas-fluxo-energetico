# Teoria em aberto — Desenvolvimento e Continuidade

**Data:** 2026-12-14 (rev. 2026-12-23) · **Status:** trabalho em curso (itens F2-1 … F2-4 do `docs/roadmap-desenvolvimento.md`)

> **Marco 2026-12-15/18/21:** F2-3 avançou de conjectura a **teorema + Hopf explícito**:
> modelo A (Onsager) estável incondicionalmente (prova em §3.2, qualquer m/Ω) e
> modelo B com `Ω_c = tr(DH)/tr(JDH)` verificado (§3.3) — teste
> `tests/test_casimir_hopf.py` (chave `hopf`) na suite. **F2-2 FECHADO (18/12):**
> Proposição 2.2 provada (§2.2 — monotonia local de F no fracionário + assíntota
> `t^(−2α)`) e verificada no bloco `prop22` da chave `frac`. **F2-1 c > 0 FECHADO
> (21/12):** teorema completo em §1.2 (a dobra persiste com custo linear; `E_c(G) =
> min_P min_I E_P(I)`, estabilidade `H ≻ 0 ⟺ I > I*` por lema de singularidade) +
> chave `foldC` + `tests/test_fold_cost.py`. **F2-4 FECHADO (23/12):** lei
> estacionária corrigida `π(g) ∝ g⁻²e^(−βℱ)` (a do doc não satisfaz
> Fokker-Planck — §4.2), normalizabilidade `σ < √(2(E²−c)/τ)`, extinção de γ < 1
> persiste com σ > 0, e Kramers na dobra com `ln τ` linear em `1/σ²` (R² = 0,9988) —
> chave `gibbs` + `tests/test_stochastic_branch.py`. **F2-3 fracionário FECHADO
> (23/12):** Ω_c(α) computado por Matignon (§3.4) — **correção:** a ordem
> fracionária *adia* o Hopf (Ω_c(α) ≥ Ω_c(1); 6,000 → 10,16 → 32,13 → ∞),
> α_min = 0,8767 (abaixo dele estável para todo Ω) — bloco `matignon` + `fig7`.
> **Extensões §1.3 FECHADAS (23/12):** γ_e/c_e heterogêneos por aresta (§1.4 —
> lei `(★_e)` por aresta, `E_c(G) = min_P E_c(P)` mantido, γ_e ≥ 1 sem dobra com
> limiar fechado), Neumann + γ ≥ 1 (§1.5 — cadeia sem dobra para todo I, losango
> bistável, Thevenin γ ≥ 1) e bacias de atração (§1.6 — grade 12×12, `F` Lyapunov,
> `F(0)` não particiona bacias, sela `I−` separa) — chave `sec13` +
> `tests/test_sec13.py` + `fig8_basins` (suíte: 24 testes / 14 arquivos).

Este documento desenvolve os quatro itens de teoria em aberto do projeto OTRA-γ e fixa a
continuidade do trabalho: enunciados, estratégias de prova, verificação numérica e próximos
passos. Cada seção indica o que já está **provado**, o que foi **desenvolvido agora**
(análise nova) e o que permanece **aberto**.

---

## 1. Dobra em redes gerais (F2-1)

### 1.1 Estado

- **Provado** (`docs/f2-1-dobra-redes-gerais.md`, 2026-12-12): c = 0, γ ∈ (0,1), fonte de
  Thévenin, k_e heterogêneos, topologia arbitrária. Limiar exato
  `E_c(G) = h(K_min)` com caminho mínimo por Dijkstra (pesos `k_e^{1/(1+γ)}`).
  Verificação: `python codigo/otra_unified.py foldG foldH` + `tests/test_fold_general.py`,
  `tests/test_fold_network_theorem.py`.
- **Provado (2026-12-21): extensão c > 0** — §1.2: a dobra persiste com custo linear;
  `E_c(G) = min_P min_I E_P(I)` (busca em caminhos simples, sem Dijkstra), estabilidade
  `H ≻ 0 ⟺ I > I*` e `E_c` crescente em c. Verificação: `python codigo/otra_unified.py
  foldC` + `tests/test_fold_cost.py`.

### 1.2 Custo linear c > 0 — TEOREMA PROVADO (2026-12-21): a dobra persiste

**Modelo.** Lei de adaptação `τ ġ_e = g_e(Δφ_e² − c − k_e g_e^{γ−1})` com c ≥ 0,
γ ∈ (0,1), fonte de Thévenin (E, g_s), φ_t = 0, I = g_s(E − φ_s). Equilíbrio não nulo:
A = {g_e > 0} ≠ ∅ com `Δφ_e² = c + k_e g_e^{γ−1}` — em aresta ativa **sempre**
Δφ_e ≠ 0 (pois Δφ_e² > c ≥ 0), o que preserva a maquinaria orientacional do §3 de
`docs/f2-1-dobra-redes-gerais.md` (orientação acíclica + decomposição em caminho).

**1. Lei de aresta.** Com `|i_e| = g_e|Δφ_e|` elimina-se g_e e sobra a forma canônica
implícita (φ := |Δφ_e|):

```
(φ² − c)·φ^{γ−1} = k_e·i_e^{γ−1},   φ > √c.              (★)
```

O lado esquerdo `R(φ) = (φ²−c)φ^{γ−1}` satisfaz
`R'(φ) = φ^{γ−2}[(1+γ)φ² + (1−γ)c] > 0`, com R(√c⁺) = 0 e R → ∞: existe função
**única** `Φ_e: (0,∞) →(√c,∞)`, C^∞ (função implícita), estritamente **decrescente**
(`R(Φ_e(i)) = k_e·i^{γ−1}` é decrescente em i) e **convexa**:

- **piso:** `Φ_e(i) ≥ √c` sempre e `Φ_e(i) → ∞` quando i → 0⁺;
- **derivada fechada**, com `g_e = i/Φ_e(i)`:
  `Φ'_e(i) = −k_e(1−γ) / [ g_e^{2−γ}(2c + (1+γ)k_e g_e^{γ−1}) ] < 0`;
- **convexidade** (`Φ'' > 0`): com `p = 1/(1−γ)`,
  `i(φ) = k^p·φ·(φ²−c)^{−p}` dá `i'(φ) = −k^p(φ²−c)^{−p−1}[(2p−1)φ² + c] < 0` e
  `i''(φ) = 2k^p·p·φ·(φ²−c)^{−p−2}[(2p−1)φ² + 2c] > 0`, logo
  `Φ''(i) = −i''(φ)/i'(φ)³ > 0`;
- **limite c → 0:** `Φ_e(i) = k_e^a·i^{−b}·(1 + O(c))` com `a = 1/(1+γ)`,
  `b = (1−γ)/(1+γ)` — a lei de potência pura do §3.1 da nota c = 0.

*Obs. de método:* o (★) da versão anterior desta nota tinha expoente `1−γ` em φ
(e uma cadeia de manipulações incompleta); a forma correta é `γ−1`, checada contra
`Δφ² = c + k·g^{γ−1}` no bloco `edge_law` da chave `foldC` (resíduo 5,7e−14).
**2. Funcional de caminho.** Num caminho simples P em série (mesma corrente I em todas
as arestas), com `φ_e = Φ_e(I)`:

```
E_P(I) = I/g_s + Σ_{e∈P} Φ_e(I),   I > 0.               (†)
```

`E_P ∈ C^∞` e **estritamente convexa** (`E_P'' = Σ Φ_e'' > 0`), com `E_P'(I) → −∞`
quando I → 0⁺ (pois `Φ' ~ −b/I`) e `E_P'(I) → 1/g_s > 0` quando I → ∞ (pois Φ' → 0⁻).
Logo existe **único** `I_P*` com `E_P'(I_P*) = 0` — mínimo global; E_P é estritamente
decrescente em (0, I_P*) e estritamente crescente em (I_P*, ∞). Definições:

```
E_c(P) = E_P(I_P*),     E_c(G) = min{ E_c(P) : P caminho simples s–t }.   (‡)
```

O conjunto de caminhos simples é finito ⇒ (‡) é bem definido. Para `E > E_c(P)` há
**exatamente duas** raízes de `E_P(I) = E`: `I₋ < I_P* < I₊`; em `E = E_c(P)` raiz dupla
(dobramento); abaixo, nenhuma.

**3. Teorema (c ≥ 0, γ ∈ (0,1), Thévenin).** Com (‡):

1. **(Limite inferior)** Todo equilíbrio não nulo satisfaz `E ≥ E_c(G)`.
2. **(Exatidão)** Para todo `E ≥ E_c(G)` existe equilíbrio não nulo suportado num
   caminho P* com `E_c(P*) = E_c(G)`; para `E > E_c(G)` há **exatamente dois**
   equilíbrios suportados em P* (ramos I₋ e I₊) e em `E = E_c(G)` o equilíbrio está
   no dobramento.
3. **(Estabilidade)** O Hessiano de F restrito ao suporte ativo tem estrutura
   `H = diag(d_e) − (2I²/D)·vvᵀ` com `d_e = (1+γ)I²/g_e³ + (1−γ)c/g_e > 0`,
   `v_e = g_e^{−2}`, `D = s + 1/g_s`, `s = Σ_{e∈P} 1/g_e`, e vale
   **`H ≻ 0 ⟺ I > I_P*`**; para `I < I_P*` há **exatamente um** autovalor negativo;
   em `I = I_P*` há exatamente um autovalor nulo — **dobra não degenerada**.
4. **(Monotonia no custo)** `E_c(G)` é estritamente crescente em c e
   `E_c(G; c → 0⁺) = E_c(G; c = 0)` — o teorema c = 0 é o limite.

*Prova.*
**(1) Limite inferior.** Se I = 0, os potenciais seriam constantes em cada componente
de A, logo Δφ_e = 0 em toda aresta ativa — contradiz `Δφ_e² > c ≥ 0`. Então I > 0 e
s, t estão na mesma componente de A; `φ_s = E − I/g_s < E` e
`φ_s = φ_t + Σ_{e∈P} Δφ_e > 0`. Oriente cada aresta ativa do maior para o menor
potencial (possível pois Δφ_e ≠ 0): o digrafo D é **acíclico** e as correntes
`i_e = g_e|Δφ_e| > 0` seguem a orientação. Kirchhoff vale em todo nó exceto s
(injeção I) e t (retirada I); um fluxo acíclico de valor I decompõe-se em caminhos
dirigidos s→t com pesos positivos somando I, logo existe caminho dirigido **simples**
P com `0 < i_e ≤ I` para toda e ∈ P. Ao longo de P as quedas positivas telescopam:

```
E = I/g_s + (φ_s − φ_t) = I/g_s + Σ_{e∈P} Φ_e(i_e)
  ≥ I/g_s + Σ_{e∈P} Φ_e(I)          (Φ_e decrescente e i_e ≤ I)
  ≥ E_P(I) ≥ min_Q E_c(Q) = E_c(G).                       ∎
```

**(2) Exatidão.** Seja P* atingindo o mínimo em (‡) (finitos ⇒ existe) e I* = I_{P*}*.
Dado `E ≥ E_c(G)`: `E_{P*}` é contínua, `E_{P*}(I*) = E_c(G) ≤ E` e
`E_{P*}(I) → ∞` em I → 0⁺ e I → ∞; o conjunto `{I : E_{P*}(I) ≤ E}` é não vazio e
compacto, e pela monotonia estrita de cada ramo existe **exatamente** uma raiz em
(0, I*) e exatamente uma em (I*, ∞) — são I₋ < I* < I₊ (ou I = I* se
`E = E_c(G)`). Construção do equilíbrio: `g_e = I/Φ_e(I)` para e ∈ P*, g_e = 0 fora.

- *Aresta:* `Δφ_e = I/g_e = Φ_e(I)` satisfaz (★) com i = I, ou seja
  `Δφ_e² = c + k_e g_e^{γ−1}` ✓.
- *Kirchhoff:* em série a corrente é comum I nos nós internos ✓; a fonte dá
  `φ_s = Σ_{e∈P*} Φ_e(I) = E − I/g_s` exatamente por (†) ✓.
- *Arestas fora de P\* (g = 0):* em `x_f = g_f^{1−γ}`,
  `ẋ_f = (1−γ)(x_f(Δφ_f² − c) − k_f) < 0` para x_f pequeno ⇒ extinção em tempo finito
  e g_f = 0 permanece (mesmo argumento do §3.3 da nota c = 0, com o termo `−c·g_f`
  ajudando) ✓.
- Em `E = E_c(G)` a raiz é I* com `E'(I*) = 0` — o equilíbrio está **no dobramento**;
  para `E > E_c(G)` os dois ramos dão dois equilíbrios distintos suportados em P* ✓. ∎
**(3) Estabilidade.** No suporte P* a rede reduz-se ao caminho em série com a fonte:
`J = E²/D`, `I = E/D`, `D = s + 1/g_s`, `s = Σ 1/g_e`. Diferenciando
(`∂J/∂g_e = Δφ_e² = I²/g_e²`; `∂²J/∂g_e² = 2I²/(D g_e⁴) − 2I²/g_e³`) e somando
`∂²/∂g_e²(c·g_e + k_e g_e^γ/γ) = (γ−1)k_e g_e^{γ−2}`, o Hessiano de
`F = −J + Σ_e (c·g_e + k_e g_e^γ/γ)` é

```
H_ef = [ (1+γ)I²/g_e³ + (1−γ)c/g_e − 2I²/(D g_e⁴) ]·δ_ef − (2I²/D)·v_e·v_f,
v_e = g_e^{−2},
```

onde a lei de aresta foi usada na forma `I² = c·g_e² + k_e·g_e^{γ+1}` (equivalente a
`k_e g_e^{γ−2} = I²/g_e³ − c/g_e`). Logo `H = diag(d_e) − (2I²/D)·vvᵀ` com
`d_e = (1+γ)I²/g_e³ + (1−γ)c/g_e` — **todos os termos positivos** para c ≥ 0
(com c = 0 recupera `d_e = (1+γ)k_e g_e^{γ−2}` da nota c = 0).

**Lema (singularidade ⟺ dobramento).** `H` é singular **sse** `E'(I) = 0`.

- **(⇐)** Os equilíbrios sobre P* são parametrizados por I:
  `g_e(I) = I/Φ_e(I)`, `E = E_P(I)`. Diferenciando o sistema `G(g(I), E(I)) = 0`
  (com `G = ∂F/∂g`) obtém-se `H·g'(I) = (2I²/E)·E'(I)·v`, pois
  `∂G/∂E = −(2I²/E)·v`. Se `E'(I) = 0` então `H g' = 0`, e
  `g'_e = (Φ_e − I·Φ'_e)/Φ_e² > 0` ⇒ `g' ≠ 0` ⇒ H singular.
- **(⇒)** Se `H w = 0` com w ≠ 0: de `diag(d)·w = α·v·(vᵀw)` (`α = 2I²/D > 0`),
  `vᵀw = 0` daria `w = 0` (pois d_e > 0); logo `vᵀw ≠ 0` e
  `ker H = span{diag(d)⁻¹v}` (dimensão 1). Se `E'(I) ≠ 0`, a mesma identidade dá
  `v ∝ H·g'(I) ∈ range(H)`; mas `w ⊥ range(H)` ⇒ `vᵀw = 0` — contradição.
  Logo H singular ⇒ `E'(I) = 0`. ∎

Como `E_P'' = Σ Φ_e'' > 0`, `E'` é estritamente crescente com raiz única I_P*:
`{I : H singular} = {I_P*}`, e a assinatura de H é constante em (0, I_P*) e em
(I_P*, ∞).

**Contagem (Sylvester).** Os menores principais líderes de H são
`Δ_k = (Π_{i≤k} d_i)·(1 − α·Σ_{i≤k} v_i²/d_i)`; os colchetes são estritamente
decrescentes em k (cada aresta soma um termo positivo). Se o colchete final é > 0,
todos são > 0 ⇒ H ≻ 0. Se o colchete final é < 0, com `Δ₀ = 1 > 0` e `Δ_m < 0`,
os pivôs `p_k = Δ_k/Δ_{k−1}` são positivos enquanto o colchete é positivo, negativos
exatamente no primeiro cruzamento e positivos depois (o colchete permanece negativo)
⇒ **exatamente um pivô negativo ⇒ exatamente um autovalor negativo**.

**Sinal.** Quando I → ∞: `g_e = I/Φ_e(I) → ∞` (pois Φ_e → √c), `s → 0` e
`Σ v_e²/d_e = Σ 1/[2c·g_e³ + (1+γ)k_e·g_e^{γ+2}] = O(I^{−3})`, logo
`α·Σ v_e²/d_e → 0 < 1`: o colchete final é positivo. Portanto H ≻ 0 para I > I_P* e,
pela contagem, exatamente um autovalor negativo para I < I_P*. Em I = I_P* o kernel é
`span{g'(I*)}` (1-dimensional, pois `ker H ⊂ span{diag(d)⁻¹v}`): **exatamente um
autovalor nulo**, e o autovalor que cruza o zero muda de sinal — dobra não degenerada
(saddle-node). ∎

**(4) Monotonia em c.** Para `c₂ > c₁ ≥ 0`: `R_{c₂}(φ) = R_{c₁}(φ) − (c₂−c₁)φ^{γ−1} < R_{c₁}(φ)`,
então para atingir o mesmo `k_e·i^{γ−1}` é preciso φ maior, logo
`Φ_e^{c₂}(i) > Φ_e^{c₁}(i)` para todo i > 0 ⇒ `E_P^{c₂}(I) > E_P^{c₁}(I)` em todo I ⇒
minimos maiores ⇒ `E_c(G)` estritamente crescente em c. A continuidade `c → 0⁺` segue
da convergência uniforme em compactos da raiz da equação implícita (perturbação
regular); verificado numericamente (4,2e−7 de erro relativo para c = 1e−9). ∎

**Verificação numérica (2026-12-21, chave `foldC` + `tests/test_fold_cost.py`):**

- **Lei de aresta:** residual `|Δφ² − c − k·g^{γ−1}|` ≤ **5,7e−14**; `Φ ≥ √c` (mín
  1,011·√c na grade); `Φ'` fechada vs diferenças finitas: **1,6e−9**; convexidade
  (2ª diferença central) ≥ 4,2e−9 > 0; `c = 1e−9` vs `c = 0`: 4,2e−7; `Φ^c > Φ⁰`
  em toda a grade ✓.
- **3 grafos** (γ = 0,5, g_s = 1, c = 0,25): CIs colapsam abaixo de 0,99·E_c e
  convergem acima de 1,02·E_c:

| Grafo | E_c (c=0) | E_c (c=0,25) | I* | I₋ / I₊ @1,02E_c | max g abaixo | rel. err acima | λmin(I₊) | λmin(I₋) (nº neg.) | \|λ\| na dobra |
|---|---|---|---|---|---|---|---|---|---|
| hetero_trap (k heterogêneo, 4 caminhos) | 2,0000 | **2,7190** | 0,3963 | 0,2524 / 0,6007 | 0 | 2,8e−10 | 0,108 | −0,331 (1) | 1,5e−10 |
| losango | 2,9512 | **3,2237** | 0,6813 | 0,4646 / 0,9710 | 0 | 5,6e−10 | 0,294 | −0,937 (1) | 1,1e−10 |
| theta_L3 | 4,0000 | **4,4441** | 0,9108 | 0,6182 / 1,3039 | 0 | 1,2e−9 | 0,175 | −0,553 (1) | 7,0e−10 |

  Em todos: `E'(I*) = 0` (< 1e−15), `‖gradF‖` no ponto de dobra < 3e−15, H ≻ 0 no
  ramo I₊, exatamente **um** autovalor negativo no ramo I₋ e um autovalor nulo
  (~1e−10) na dobra — o item 3 é verificado ponto a ponto.
- Comando: `python codigo/otra_unified.py foldC` (alias `F2-1C`); artefatos em
  `codigo/results.json` (chave `fold_cost`).

**O que muda vs c = 0:**

- `E_c(G)` deixa de ser aditiva em arestas (`K_P = Σ k_e^a`): (‡) não é mais uma
  distância de Dijkstra — a busca é sobre caminhos simples (finitos; enumeração
  para grafos pequenos; heurística/exato em larga escala em aberto, §1.3).
- O piso `Φ_e ≥ √c` penaliza cada aresta extra: em hetero_trap, E_c por nº de
  arestas 2→6,0487 · 3→2,7190 · 4→6,0583 — o ótimo continua o de 3 arestas, mas a
  folga para a rota de 2 arestas encolhe de 2,95× (c = 0) para 2,22×.
- O critério de estabilidade continua sendo a desigualdade implícita
  `1 > (2I²/D)·Σ v_e²/d_e`, mas agora **equivale** a `I > I*` via o lema de
  singularidade (em c = 0 a equivalência era uma identidade algébrica).
- A prova cobre c = 0 como caso particular: todos os passos valem para c ≥ 0.

*Status (2026-12-21): prova completa escrita nesta seção + verificação automatizada
(`foldC` / `test_fold_cost.py`). Pendente apenas a revisão humana antes de citar no
artigo (mesma ressalva do teorema c = 0).*

### 1.3 Aberto

1. ~~γ_e distintos por aresta e c_e heterogêneos~~ ✅ **FECHADO 2026-12-23** (§1.4).
2. ~~Modo Neumann (corrente imposta) e γ ≥ 1~~ ✅ **FECHADO 2026-12-23** (§1.5).
3. ~~Bacias de atração~~ ✅ **FECHADO 2026-12-23** (§1.6).
4. Validação humana da prova F2-1 (c = 0 e c > 0, §1.2) antes de citar no artigo.
5. Busca eficiente de `E_c(G) = min_P min_I E_P(I)` com c > 0: o funcional não é
   aditivo em arestas ⇒ sem Dijkstra; exato por enumeração de caminhos simples em
   grafos pequenos (heurística/exato em larga escala em aberto).

### 1.4 γ_e e c_e heterogêneos por aresta

**Proposição (extensão do §1.2; enunciada como proposição por pendência de validação humana, §1.3 item 4).** Cada aresta `e` tem seu próprio par
`(k_e, γ_e, c_e)`, todos com `γ_e < 1`. A estacionariedade por aresta vira a **lei
de aresta generalizada**

```
(φ_e² − c_e) · φ_e^(γ_e−1) = k_e · i^(γ_e−1)          (★_e)
```

com `Φ_e(i) = ∫₀ⁱ φ_e`, **convexa** (`Φ_e'' > 0`) e piso `Φ_e ≥ √c_e`. Para um
caminho `P` o funcional é

```
E_P(I) = I/g_s + Σ_{e∈P} Φ_e(I),   E_P''(I) = Σ Φ_e''(I) > 0,
```

ou seja **estritamente convexo mesmo com parâmetros distintos**: existe mínimo
único `I*` (`E_P'(I*) = 0`) e, para `E > E_c(P)`, exatamente dois ramos
`I− < I* < I+`. O argumento do §1.2 passa aresta a aresta (cada `(★_e)` tem o mesmo
limite `i → 0` dominado por `c_e`), logo

```
E_c(G) = min_P E_c(P)          (mesma escolha de caminho, prova idêntica)
```

**Regime γ_e ≥ 1.** Se **todas** as arestas do caminho têm `γ_e ≥ 1`, então
`E_P' > 0` em `(0,∞)`: **não há dobra** e o limiar de existência é o valor de
limite `I → 0+`

```
E_c(P) = Σ_{γ_e=1} √(c_e + k_e) + Σ_{γ_e>1} √(c_e),    I* = 0
```

(acima dele existe ramo único estável; abaixo, extinção). O caso **misto**
(`γ_e < 1` junto com `γ_e ≥ 1` no mesmo caminho) fica fora do escopo verificado
e é rejeitado explicitamente.

**Verificação** (chave `sec13`, `tests/test_sec13.py`, 3 grafos heterogêneos
`het_trap`/`het_losango`/`het_theta` com `γ_e ∈ [0,344; 0,650]` e
`c_e ∈ [0; 0,30]` por aresta):

- abaixo de `0,99 E_c` **tudo extingue** (`max_g_below = 0` em todos os grafos);
- acima, o estado converge ao ramo `I+` do caminho vencedor com
  **rel ≤ 1,46×10⁻⁹** e as arestas fora do caminho são podadas (`< 10⁻⁶`);
- em `I−` o hessiano restrito tem **exatamente 1 autovalor negativo** (3/3 grafos);
- na dobra `|λ_min| ≤ 1,44×10⁻⁹` (singularidade) e `‖∇F‖_∞ ≤ 3,11×10⁻¹⁵`;
- a lei `(★_e)` fecha com resíduo ≤ **3,11×10⁻¹⁵**;
- caso uniforme reproduz o `foldC` com `rel < 10⁻¹⁰` (mesmo `I*`, `E_c`, ramos).

*Status (2026-12-24): argumento de extensão do §1.2 (mesma estrutura de prova) +
verificação numérica completa em 3 grafos heterogêneos; revisão humana pendente
(§1.3, item 4) — por isso enunciado como **Proposição**, não Teorema.*

### 1.5 Modo Neumann (corrente imposta) e γ ≥ 1

**Cadeia em série, Neumann, γ < 1.** Com corrente `I` imposta, a estacionariedade
exige a **mesma corrente em todas as arestas**, logo

```
g_e* = I / φ_e(I)          (único, para todo I > 0)
```

não há dobra: o equilíbrio existe e é estável (`H ≻ 0`) para **todo** `I > 0`
(testado em `I ∈ [0,05; 10]`, `rel ≤ 1,53×10⁻⁹`, `λ_min ≥ 1,49×10⁻²`).

**Losango Neumann, γ < 1, c > 0.** O equilíbrio interior simétrico é **sela**
(`λ = [−2,12 | 6,89 × 3]`) e as **duas faces** (ramos esquerdo/direito) são
estáveis: cada uma converge ao ramo teórico `g = I/φ(I)` (`rel ≤ 2,46×10⁻¹⁰`,
`λ_min(face) = 1,86 > 0`) — **bistabilidade** com dois atraidores simétricos.

**Thevenin, γ ≥ 1.** `F` é convexa (`k γ ≥ 1` ⇒ termo `k/γ·g^γ` convexo e
`−J` côncava, soma convexa): **sem dobra** para qualquer `E`. O limiar é o
mesmo fechado do §1.4 (`Σ√(c+k)` para `γ = 1`, `Σ√c` para `γ > 1`); acima dele
existe **um único equilíbrio estável** (`rel ≤ 1,83×10⁻¹¹`, `λ_min > 0`) e
abaixo tudo **extingue assintoticamente** (`g < 2×10⁻²⁸`, sem extinção em tempo
finito: eventos não-terminais para `γ ≥ 1`). Para `γ = 1` o ponto crítico de
corrente `I_c = (E_c′ − E_c)/g_s` fecha com **err ≤ 1,1×10⁻¹⁵**.

### 1.6 Bacias de atração

O teorema do §1.2 **localiza equilíbrios, não bacias**. Em `het_trap` com
`E = 1,15 E_c` (mesmo cenário do §1.4), grade 12×12 de condições iniciais
(`x = g₀` no caminho ótimo, `y = g₀` no resto):

- **exatamente dois atraidores**: extinção (38 pontos) e ramo `I+` (106 pontos);
  nenhum terceiro destino em 144 trajetórias;
- **`F` é Lyapunov**: `ΔF ≤ 1,33×10⁻¹⁵` ao longo de **toda** trajetória;
- **`F(0)` não particiona as bacias**: existem pares de CI com o *mesmo*
  `F(0)` (diferença `3,2×10⁻⁴`, isto é `8,5×10⁻⁶` do range `37,9`) em bacias
  **diferentes** — o valor do funcional não decide o destino;
- a **sela `I−`** (`λ = [−1,95 | 8,3 | 11,8]`) é a separatriz local:
  `+ε` converge ao ramo `I+`, `−ε` à extinção;
- os finais do ramo `I+` batem com a teoria (`rel ≤ 2,73×10⁻⁹`).

Figura: `fig8_basins.{png,svg,pdf}` (mapa de bacias com separatrizes `I−`/`I+`).

---

## 2. Fluxo fracionário de Caputo (F2-2)

### 2.1 Estado

- **Proposição 6** (artigo): relaxação `‖g − g*‖ ~ t^(−α)` por Mittag-Leffler,
  verificada numericamente (losango, Neumann, γ = 2, esquema L1;
  `python codigo/otra_unified.py frac`, `tests/test_fractional.py`).
- **Proposição 2.2 (monotonia local de F):** ✅ **PROVADA em 2026-12-18** — §2.2
  (solução exata, lemma de ortogonalidade, monotonia, assíntota `t^(−2α)`) +
  verificação no bloco `prop22` da chave `frac` e em `tests/test_fractional.py`.
  Permanece **aberta** a monotonia *global* do fluxo não linear (§2.3) e a
  positividade g > 0; a limitação do esquema L1 para h grande (§4 do artigo)
  segue documentada.

### 2.2 Proposição 2.2 — PROVADA (2026-12-18): monotonia local de F

**Proposição.** Seja F ∈ C² perto de um mínimo interior não degenerado g*
(H = Hess F(g*) ≻ 0, γ ≥ 1) e o fluxo fracionário linearizado de Caputo

```
τ^α · D_t^α ε = −M·H·ε,   ε = g − g*,   M = diag(g*) ≻ 0,   ε(0) = ε₀,
```

com α ∈ (0,1]. Então:

1. **Solução exata:** `ε(t) = E_α(−t^α·M·H/τ^α)·ε₀`;
2. **Espectro:** M·H tem autovalores reais λᵢ > 0;
3. **Ortogonalidade:** autovetores de M·H com autovalores distintos são
   **H-ortogonais**;
4. **Monotonia:** `F(g(t)) − F* = ½·Σᵢ cᵢ²·(vᵢᵀHvᵢ)·E_α(−λᵢ t^α/τ^α)²` é
   **não crescente** em t;
5. **Assíntota:** `F(g(t)) − F* ~ C·t^(−2α)` com `C > 0`.

*Prova.*

**(1)** O operador de Caputo é linear e comuta com transformações lineares
constantes. Com `ε̃ = M^{1/2}ε`:

```
D_t^α ε̃ = M^{1/2}·D_t^α ε = −(1/τ^α)·M^{1/2}HM^{1/2}·ε̃ = −(1/τ^α)·S·ε̃,
S := M^{1/2}·H·M^{1/2} ≻ 0  (simétrica).
```

S se diagonaliza por ortogonal Q (S = QΛQᵀ, λᵢ > 0). Com `ỹ = Qᵀε̃`, cada
componente satisfaz `D_t^α ỹᵢ = −(λᵢ/τ^α)·ỹᵢ`, cuja solução única é
`ỹᵢ(t) = ỹᵢ(0)·E_α(−λᵢ t^α/τ^α)` — daí (1).

**(2)** M·H é semelhante a S: `M^{−1/2}·(M·H)·M^{1/2} = M^{1/2}HM^{1/2} = S ≻ 0`,
logo seus autovalores são reais e positivos.

**(3) Lemma.** Se `M·H·vᵢ = λᵢ·vᵢ` então `H·vᵢ = λᵢ·M^{−1}·vᵢ`. Para λᵢ ≠ λⱼ:

```
vᵢᵀHvⱼ = λⱼ·vᵢᵀM^{−1}vⱼ   (equação de vⱼ)
       = λᵢ·vᵢᵀM^{−1}vⱼ   (equação de vᵢ, transposta)
⇒ (λᵢ − λⱼ)·vᵢᵀM^{−1}vⱼ = 0 ⇒ vᵢᵀM^{−1}vⱼ = 0 ⇒ vᵢᵀHvⱼ = 0.   ∎
```

Em um bloco degenerado E_λ, `H|_{E_λ} = λ·M^{−1}|_{E_λ}` é definida positiva
(`uᵀHu = λ·uᵀM^{−1}u > 0`), então gram-schmidt em H sobre o bloco mantém
autovetores e produz uma base {vᵢ} **H-ortonormal** global.

**(4)** Com a base H-ortonormal, `ε₀ = Σᵢ cᵢ·vᵢ` com `cᵢ = vᵢᵀHε₀` e, pela
expansão de Taylor de F ∈ C² (aproximação quadrática):

```
F(g(t)) − F* = ½·εᵀHε + O(‖ε‖³)
             = ½·Σᵢ cᵢ²·(vᵢᵀHvᵢ)·E_α(−λᵢ t^α/τ^α)² + O(‖ε‖³).
```

Cada fator `E_α(−λt^α)` é **positivo e estritamente decrescente** em [0,∞):
para α ∈ (0,1], `x ↦ E_α(−x)` é completamente monotona (Pollard 1948), isto é
`(−1)ⁿ·dⁿ/dxⁿ·E_α(−x) ≥ 0` — em particular n = 0 (positividade) e n = 1
(decrescência); para α = 1 é `e^{−x}`. Logo `E_α²` é decrescente, cada termo
`½cᵢ²(vᵢᵀHvᵢ)E_α²` é positivo e não crescente, e a **soma é não crescente**.
A monotonia vale exatamente para a energia quadrática (fluxo linearizado) e,
para F não quadrática, com o resto `O(‖ε‖³)` controlado localmente — é o
sentido de "local". ∎

**(5)** Assíntota de Mittag-Leffler: `E_α(−λt^α) ~ 1/(λ·Γ(1−α)·t^α)` (t → ∞),
donde `F − F* ~ [Σ_{λᵢ=λmin} cᵢ²(vᵢᵀHvᵢ)/(2λᵢ²)]·t^(−2α)/Γ(1−α)² = C·t^(−2α)`
com `C > 0`. ∎

Isso explica e formaliza a observação numérica da Fig. 5 (curvas "não crescentes")
e complementa a Proposição 6 (que trata ‖ε‖, não F). *Obs. de método: a versão
prévia desta nota assumia "modos ortogonais" sem justificativa — a hipótese é o
lemma (3), agora provado.*

**Verificação numérica (2026-12-18, chave `frac`, bloco `prop22` em `results.json`
+ `tests/test_fractional.py`):**

- **Lemma (3):** `max|vᵢᵀHvⱼ|` entre grupos de autovalores distintos = **4,0e−16**;
  base após gram-schmidt: 8,3e−17; modal vs. forma quadrática direta: 8,9e−16.
- **Espectro (2):** λ = {0,629961; 1,889882 (×3)} — reais e positivos ✓.
- **Monotonia (4):** F modal não crescente para α ∈ {1,0; 0,9; 0,7; 0,5} ✓;
  `E_α > 0` e decrescente em toda a grade (121 pontos × λ ∈ {0,1; 1; 5}) ✓.
- **Assíntota (5):** slopes log-log tardios **−1,841 / −1,435 / −0,993** vs.
  `−2α = −1,8 / −1,4 / −1,0` (janela t ∈ [60,112]).
- **Backend Mittag-Leffler** (`ml_neg` em `otra_unified.py`): série direta em
  precisão adaptativa (mpmath), com `exp` p/ α = 1 e `erfcx` p/ α = 1/2; validada
  contra série conservadora (2,2e−16), `erfcx` (1,8e−16) e positividade/monotonia
  em grade. *Obs. de método:* α em float quebra a série (erro de argumento em Γ
  multiplicado pelo pico `e^{x^{1/α}}` — α = 0,3, x = 3 dava −24,8 em vez de
  +0,212); usa-se decimal exato (`mp.mpf('0.3')`). `mpmath` entrou no
  `pyproject.toml`.

**Positividade (g > 0) — permanece aberto:** no caso inteiro usa-se fator integrante; para Caputo não há
regra da cadeia. Caminho proposto: para γ ≥ 1 a dinâmica em u = log g,
`τ^α D^α u = Δφ² − c − k·e^{(γ−1)u}`, tem segundo membro limitado inferiormente
(Δφ² ≥ 0, c, k fixos) → por comparação escalar com `D^α u ≥ −C` (solução
`u(t) ≥ u(0) − C t^α/Γ(1+α)`), u explodir para −∞ exige tempo infinito → g > 0
preservado em tempo finito. **A provar.**

### 2.3 Aberto

1. Monotonia **global** de F (não apenas local/linearizada) para α ∈ (0,1).
2. Positividade g > 0 com γ ≥ 1 (caminho em §2.2) e com γ < 1 (x = g^{1−γ} e
   extinção em tempo finito vs. fracionário).
3. Estabilidade do esquema L1 (referência: Tang–Yu–Zhou 2019 já citada no artigo).

---

## 3. Acoplamento de Casimir e bifurcação de Hopf (F2-3)

### 3.1 Modelo

Proposição 5.3 do artigo: acoplamento antisimétrico (giroscópico) no setor g preserva
Ḟ ≤ 0 e o conjunto de estacionários, mas pode gerar oscilação. Modelo concreto
(**corrigido em 2026-12-14**: a forma `−(I − ΩJ)diag(g)∇F` não preserva Ḟ ≤ 0 em
geral, pois `∇FᵀJ·diag(g)∇F` não se anula; a forma certa é somar a parte
antissimétrica **à esquerda**, como em Onsager `L = S + A`):

```
τ·ġ = −(D(g) + Ω·A)·∇F(g),   D(g) = diag(g) ≻ 0,  Aᵀ = −A
```

- **Ḟ ≤ 0 exatamente:** `Ḟ = −(1/τ)·[∇FᵀD∇F + Ω·∇FᵀA∇F] = −(1/τ)·∇FᵀD∇F ≤ 0`,
  porque `∇FᵀA∇F = 0` para A antissimétrica.
- **Estacionários inalterados:** `D + ΩA` é invertível (parte simétrica D ≻ 0),
  logo `(D + ΩA)∇F = 0 ⇔ ∇F = 0` — os mesmos equilíbrios do fluxo de gradiente.

Linearizando em um equilíbrio interior g* (H = Hess F(g*) ≻ 0, estável):

```
τ·δġ = −(D* + Ω·A)·H·δg,   D* = diag(g*).
```

### 3.2 Teorema (modelo A): estabilidade incondicional para TODO m — sem Hopf

**Teorema (2026-12-15).** Seja `τ·ġ = −(D(g) + Ω·A)·∇F(g)` com `D = diag(g) ≻ 0`,
`Aᵀ = −A`, e seja g* um equilíbrio interior **não degenerado** (`H = Hess F(g*) ≻ 0`).
Então o linearizado `−(D* + ΩA)·H` é Hurwitz para **todo Ω ∈ ℝ e todo m**: não há
bifurcação de Hopf dentro do framework de Onsager.

*Prova (4 linhas).* Os autovalores de `(D* + ΩA)H` são os de
`H^{1/2}(D* + ΩA)H^{1/2} = S + Ω·B` (similaridade, `H^{1/2}` invertível), com
`S = H^{1/2}D*H^{1/2} ≻ 0` simétrica e `B = H^{1/2}AH^{1/2}` antissimétrica.
Para autovetor x: `λ = (x*Sx + Ω·x*Bx)/(x*x)` e `x*Bx` é puramente imaginário,
logo `Re λ = x*Sx/(x*x) > 0` para `(D*+ΩA)H` → `Re λ < 0` para o linearizado. ∎

**Consequência (LaSalle):** com `Ḟ = −(1/τ)∇FᵀD∇F ≤ 0` e subníveis pré-compactos,
todo fluxo converge para o conjunto `∇F = 0` — **mesmo com acoplamento Casimir**.
A "oscilação" da Prop. 5.3 do artigo é real (autovalores complexos, amortecidos,
frequência crescente com Ω), mas a **perda de convergência linear não ocorre** neste
modelo; perda de convergência *ao minimizador* só via mudança de bacias em F não
convexa (γ < 1). **Prop. 3.2 anterior (m = 2) é caso especial do teorema.**

**Verificação numérica (`tests/test_casimir_hopf.py`, chave `hopf`):**
- Modelo A: m = 2 (paralelos) e m = 4 (losango), Ω ∈ [0,50] → `max Re λ < 0`
  em toda a grade (−0,630 e −0,630; o pior caso é Ω = 0).
- Sondagem extra (2026-12-15): 60 sorteios × m ∈ {2,3,4,6,9} × Ω ∈ {0…1000} →
  `max Re λ = −0,021 < 0` — **nenhuma exceção** ao teorema.

### 3.3 Modelo B (fora de S ≽ 0): Hopf explícito em m = 2

A outra forma de acoplar — **à direita**, no mobilidade:
`τ·ġ = −(I − Ω·J)·D·∇F` — tem parte simétrica `D − (Ω/2)[J,D]`, que **não** é
sempre definida (a simetria de Onsager quebra: `Ḟ = −∇Fᵀ[D − (Ω/2)[J,D]]∇F` pode
ser positivo). Fora do framework, o destino é diferente:

**Proposição (m = 2).** Com J = [[0,−1],[1,0]], o sistema é estável sse
`tr(DH) − Ω·tr(JDH) > 0` (pois `det = (1+Ω²)·det D·det H > 0` sempre). Logo:

```
tr(JDH) > 0  ⇒  HOPF EXATO em  Ω_c = tr(DH)/tr(JDH)      (cruza o eixo imaginário)
tr(JDH) = 0  ⇒  estável para todo Ω                       (simetria: d₁ = d₂ ou H₁₂ = 0)
```

`tr(JDH) = (d₁ − d₂)·H₁₂` — o Hopf exige **assimetria** (k₁ ≠ k₂) **e** acoplamento
(H₁₂ ≠ 0; dois canais paralelos de Dirichlet têm H₁₂ = 0 e não têm Hopf).

**Verificação numérica (2026-12-15):**
- k = [1,2]: `Ω_c(pred) = 6,000` vs `Ω_c(num) = 6,000`, `Re(λ)|_{Ω_c} = 2,2e−16`;
  estável em Ω < Ω_c, instável em Ω > Ω_c.
- k = [1,4]: `Ω_c = 3,333` (Re = 5,6e−16). k = [1,1] (simétrico): `tr(JDH) = 0`,
  sem Hopf — confirma a hipótese de assimetria.
- Sondagem geral: 200 pares (H, D) aleatórios → critério confirmado com folga
  mínima 0,128 (nunca violado).

**Leitura da Prop. 5.3 do artigo:** a instabilidade/"perda de convergência" que ela
prevê corresponde ao **modelo B** (fora de L = S + A com S ≽ 0), não ao modelo A —
no modelo A a estabilidade é incondicional (3.2). *Obs. de método: a primeira versão
desta nota usou `(I − ΩJ)D·H` com a leitura de Onsager e foi **refutada pela própria
checagem*** (`tr(J·D·H) ≠ 0`) — a correção separou os dois modelos.*

### 3.4 Caso fracionário (Matignon) — Ω_c(α) COMPUTADO (2026-12-23)

Para `D_t^α x = M·x`, estabilidade sse `|arg λ_i(M)| > α·π/2` (Matignon, já citado
no artigo). **Correção (2026-12-23):** a nota anterior dizia "o setor instável
alarga-se ao redor do eixo positivo → Ω_c(α) ≤ Ω_c(1) (a ordem fracionária
**adianta** o Hopf)" — a desigualdade estava **invertida**. Com α < 1 o cone
instável `{|arg λ| ≤ απ/2}` é mais **estreito** que o semiplano `Re λ > 0`, então
autovalores pós-Hopf (`Re λ > 0`, logo acima de Ω_c(1), onde arg ≈ ±π/2) continuam
**estáveis**: a ordem fracionária **ADIA** o Hopf.

- **Modelo A:** `Re λ < 0 ⇒ |arg λ| ≥ π/2 > απ/2` para todo α — **sem Hopf também
  no caso fracionário** (margem mínima numérica 0,008 rad na grade Ω ∈ [0,50]).
- **Modelo B (m = 2, k = [1,2]):** com `L = −(I − ΩJ)·D·H`, a instabilidade
  fracionária exige `|arg(−μ)| ≤ απ/2`, só alcançável para α > α_min. Varredura
  α × Ω (chave `hopf`, bloco `matignon`; bisseção em Ω com Ω_max = 10⁷):

  | α | 0,50 | 0,70 | 0,80 | 0,85 | 0,90 | 0,95 | 1,00 |
  |---|---|---|---|---|---|---|---|
  | Ω_c(α) | ∞ | ∞ | ∞ | ∞ | **32,13** | **10,16** | **6,000** |

  `Ω_c(1) = 6,000` reproduz `tr(DH)/tr(JDH)` (rel. 10⁻⁹) e **Ω_c(α) ≥ Ω_c(1) para
  todo α**, monotônica. **Limiar:** `α_min = 0,8767134` — abaixo dele o modelo B é
  estável para **todo Ω** (bisseção vs forma fechada `(2/π)·arctan(Im/Re)` do
  autovalor de `J·D·H`: rel. 8,5×10⁻⁸). Verificação independente: raízes
  `s^α = λ` no ramo principal × critério de Matignon — 0 divergências em 96
  autovalores.
- Figura: `figuras/fig7_matignon_frac.png` (esq. margem `min|arg λ| − απ/2` vs Ω
  para cada α; dir. Ω_c(α) com α_min e a reta Ω_c(1)).

### 3.5 Verificação — como reproduzir

```powershell
python codigo/otra_unified.py hopf      # chave F2-3 (alias: F2-3)
python -m pytest tests/test_casimir_hopf.py -q   # 1 passed
```

Saída: `results.json` → `casimir_hopf` (modelos A/B, Ω_c, autovalores + bloco
`matignon` com Ω_c(α)/α_min) + `figuras/fig6_casimir_hopf.png` (painel esquerdo:
max Re λ do modelo A; direito: min Re λ do modelo B com Ω_c marcado) +
`figuras/fig7_matignon_frac.png` (§3.4).

### 3.6 Aberto

1. ~~Ω_c(α) no caso fracionário (Matignon aplicado aos autovalores de B).~~
   ✅ **FECHADO (2026-12-23)** — §3.4: Ω_c(α) computado (adiamento do Hopf,
   α_min = 0,8767) + `fig7_matignon_frac`.
2. Simulação **não linear** do modelo B perto de Ω_c (ciclo limite? a instabilidade
   linear é confirmada; o atrator não linear é a pergunta).
3. Nível de detalhe na redação da Prop. 5.3 do artigo (modelo A vs B) — decisão de
   autor antes de citar.

---

## 4. Versão estocástica (F2-4)

### 4.1 Modelo

Ruído multiplicativo (preserva o ortante — difusão se anula em g_e = 0):

```
dg_e = g_e·(Δφ_e² − c − k_e·g_e^{γ−1})/τ · dt + σ·g_e·dW_e
```

W_e movimentos brownianos independentes (ou com correlação, caso Onsager).

### 4.2 Desenvolvimento novo: transformação log e distribuição estacionária

Em u_e = log g_e (Itô):

```
du_e = [ (Δφ_e² − c − k_e·e^{(γ−1)u_e})/τ − σ²/2 ]·dt + σ·dW_e
```

- **Positividade:** trivialmente preservada (g = e^u > 0). **Correção
  (2026-12-23):** a extinção em tempo finito de γ < 1 **não desaparece** com
  σ > 0 — o ruído multiplicativo se anula em g = 0 e, em `x = g^(1−γ)`, o drift
  tem termo constante `−k/τ` lá. Em u a deriva diverge para −∞
  (`b(u) → −∞` por `k·e^(−(1−γ)|u|)`), então a fronteira u = −∞ continua
  atingível em tempo finito; o "refúgio pelo ruído" do enunciado anterior está
  **errado**. O que σ > 0 muda é o *tempo* de escape (§4.2, Kramers), não o
  destino.
- **Normalizabilidade (γ > 1):** a recorrência de u em g → 0 exige
  `b(−∞) = (E²−c)/τ − σ²/2 > 0`, isto é

  ```
  σ < σ_crit = √( 2·(E²−c)/τ )
  ```

  para `F'(0⁺) = c − E²` (potencial coercivo em g). Acima de σ_crit a massa
  escorre para g → 0 (**seleção por extinção**), coerente com o poda
  algebricamente lenta do artigo. Verificado em `gibbs`: `drift_u_at_g0 = 0,755 > 0`
  para σ = 0,7 < σ_crit = √2.
- **Distribuição estacionária (m = 1 ou potencial separável) — CORRIGIDA
  (2026-12-23):** a forma `π(g) ∝ g⁻¹e^(−βF)` que constava aqui **não satisfaz
  a Fokker-Planck de §4.1** (o fluxo J não se anula). Integrando `J = 0` com
  `b_u = −F'(e^u)/τ − σ²/2` e `D = σ²/2`:

  ```
  π(u) ∝ exp(−β·ℱ(e^u)) · e^(−u)   ⇔   π(g) ∝ g⁻² · exp(−β·ℱ(g)),
  β = 2/(τσ²),    ℱ(g) = ∫₀ᵍ F'(w) dw/w
  ℱ(g) = E²·ln((g+g_s)/g) − E²·g_s/(g+g_s) + c·ln g + k·g^(γ−1)/(γ−1)
  ```

  (o fator `g⁻²` é Jacobiano + Itô; `ℱ` é a primitiva de `F'/g`, não `F`).
  **Verificação (`gibbs`, parte a):** Euler–Maruyama em u (6×10⁴ passos,
  σ = 0,7, seed 7) vs CDF — **KS = 9,2×10⁻³** na lei corrigida contra
  **5,2×10⁻¹** na forma do doc (**56× pior**).

  **Interpretação:** o ruído multiplicativo implementa o ensemble canônico do
  funcional `ℱ` (não de F) com "temperatura" `T_eff = τσ²/2` e fator entópico
  `g⁻²`. Para γ > 1 o resultado é normalizável se e só se `σ < σ_crit` (acima);
  para **γ < 1**, `ℱ → −∞` em g → 0 e a massa escorre para a fronteira —
  **π não existe** (confirmado: a lei numérica colapsa em u → −∞).
- **Seleção de ramos (γ < 1, região de dobra) — CONJECTURA FECHADA
  (2026-12-23):** π não existe para γ < 1 (acima), então o que se mede é o
  **escape em tempo finito do ramo interior** sobre a barreira. No Itô de u a
  barreira é

  ```
  W(u) = ℱ(e^u)/τ + (σ²/2)·u ,    F'(g) = −τσ²/2   (g_A sela < g_B mínimo)
  βΔW = 2Δℱ/(τ²σ²) + (u_A − u_B)  ⇒  ln τ_esc = βΔW + ln(pref)
  ```

  **Verificação (`gibbs`, parte b):** γ = 0,5, E = 1,05·E_c = 1,8425,
  7 valores de σ ∈ [0,22 … 0,40], M = 150 trajetórias EM (dt = 0,01),
  τ via MLE com censura a direita. Resultados:

  | fit | R² | inclinação |
  |---|---|---|
  | `ln τ` vs `1/σ²` | **0,9988** | 0,314 (pred. `2Δℱ/τ²` = 0,339) |
  | `ln τ` vs `βΔW` | **0,9985** | 0,922 (pred. 1) |
  | `ln t_int` vs `1/σ²` (sem censura) | **0,9982** | 0,341 |

  → **Arrhenius confirmado:** o tempo de escape é linear em `1/σ²` com a
  inclinação teórica (a fração de ocupação satura em ~1 e serve só como
  diagnostico, R² = 0,985).

### 4.3 Aberto

1. Caso m ≥ 2 com acoplamento via Laplaciano (não separável): existência/unicidade
   de π (teoria de processos de Markov com difusão degenerada — Feller).
2. Regime de ruído forte: seleção estocástica vs. determinística na dobra (rampa de E).
3. Ruído aditivo em u com correlação (Onsager–Casimir estocástico) e produção de
   entropia (ligação com Prop. 5.1).
4. ~~Teste numérico: `tests/test_stochastic_branch.py` (Euler–Maruyama em u,
  histograma vs. π, razão de Kramers).~~ ✅ **FECHADO (2026-12-23)** — §4.2.

---

## 5. Continuidade — plano e rotina

### 5.1 Prioridades (próximas entregas)

| # | Item | Entrega | Esforço |
|---|------|---------|---------|
| ~~1~~ | ~~F2-3 m = 2 (Prop. 3.2)~~ | ✅ **FECHADO 2026-12-15:** teorema (modelo A, todo m) + Hopf Ω_c (modelo B) + `tests/test_casimir_hopf.py` | concluído |
| ~~2~~ | ~~F2-2 monotonia local (Prop. 2.2)~~ | ✅ **FECHADO 2026-12-18:** prova em §2.2 (lemma de ortogonalidade + monotonia + `t^(−2α)`) + bloco `prop22` da chave `frac` + extensão de `test_fractional.py` | concluído |
| ~~3~~ | ~~F2-1 c > 0 (§1.2)~~ | ✅ **FECHADO 2026-12-21:** teorema completo em §1.2 (lei de aresta (★), funcional convexo, limite inferior + exatidão + estabilidade `H≻0 ⟺ I>I*` via lema de singularidade) + chave `foldC` + `tests/test_fold_cost.py` (3 grafos) | concluído |
| ~~4~~ | ~~F2-4 Gibbs/Kramers (§4.2)~~ | ✅ **FECHADO 2026-12-23:** lei corrigida `π ∝ g⁻²e^(−βℱ)` (KS 9,2×10⁻³ vs 5,2×10⁻¹ do doc), normalizabilidade `σ < σ_crit`, extinção γ<1 persiste + Arrhenius Kramers (R² = 0,9988) + chave `gibbs` + `tests/test_stochastic_branch.py` | concluído |
| ~~5~~ | ~~F2-3 fracionário Ω_c(α) (§3.4)~~ | ✅ **FECHADO 2026-12-23:** varredura α × Ω com critério de Matignon — Ω_c(α) **≥** Ω_c(1) (adiamento; correção da desigualdade do §3.4), α_min = 0,8767 (estável p/ todo Ω abaixo), Ω_c(1) = 6,000 = tr(DH)/tr(JDH), crosscheck raízes × Matignon — bloco `matignon` na chave `hopf` + `fig7` + teste em `test_casimir_hopf.py` | concluído |

### 5.2 Rotina de verificação

```powershell
Set-Location "D:\Redes adaptativas\repositorio-github\redes-adaptativas-fluxo-energetico"
python -m pytest tests/ -q            # 24 passed (baseline 2026-12-23)
python codigo/otra_unified.py frac    # Prop. 6 / F2-2
python codigo/otra_unified.py foldG foldH foldC   # F2-1 (c = 0 e c > 0)
python codigo/otra_unified.py sec13   # §1.3 (heterogêneos, Neumann, bacias)
python codigo/otra_unified.py gibbs   # F2-4 (Gibbs corrigida + Kramers)
python codigo/otra_unified.py hopf    # F2-3 (modelos A/B, Omega_c)
```

CI (GitHub Actions): 4 jobs — Lean (`axiom-audit` ×4 raízes), pytest, Verilog, FPGA —
devem permanecer verdes a cada push; novo teste entra no job "Suite pytest" sem
alteração de workflow.

### 5.3 Critérios de encerramento por item

- **F2-1:** ✅ **FECHADO (2026-12-21):** prova de §1.2 escrita completa (limite inferior +
  exatidão + estabilidade + monotonia em c, com correção do (★)) + teste numérico com
  c > 0 reproduzindo E_c(G) em 3 grafos (`foldC`, `test_fold_cost.py`), incluindo a
  verificação do critério de estabilidade nos dois ramos e da singularidade na dobra.
  **Extensões §1.3 FECHADAS (2026-12-23):** γ_e/c_e heterogêneos por aresta (§1.4),
  Neumann + γ ≥ 1 (§1.5) e bacias de atração (§1.6) — chave `sec13` +
  `tests/test_sec13.py` + `fig8_basins`. Resta apenas a revisão humana
  (compartilhada com o caso c = 0).
- **F2-2:** ✅ **FECHADO (2026-12-18):** proposição 2.2 provada com resto de Taylor
  controlado (§2.2) + teste de monotonia/modal/assintota em `test_fractional.py`
  (bloco `prop22`). O que restou de "h pequeno" (artefato L1) agora é coberto pela
  verificação exata do fluxo linearizado.
- **F2-3:** ✅ **FECHADO (2026-12-15):** teorema do modelo A escrito (§3.2) + Prop. do
  modelo B com Ω_c fechado (§3.3) + teste automatizado `test_casimir_hopf.py`.
  **Extensão fracionária FECHADA (2026-12-23):** Ω_c(α) por Matignon (§3.4) —
  com a correção de que a ordem fracionária **adia** o Hopf (Ω_c(α) ≥ Ω_c(1)),
  α_min = 0,8767 e modelo A preservado — bloco `matignon` + `fig7` + teste
  `test_matignon_fractional_hopf`. Restam os itens não linear e de redação (§3.6).
- **F2-4:** ✅ **FECHADO (2026-12-23):** lei estacionária corrigida
  `π(g) ∝ g⁻²e^(−βℱ)` confirmada por KS (9,2×10⁻³ vs 5,2×10⁻¹ da forma do doc),
  normalizabilidade `σ < σ_crit` verificada, extinção γ<1 persistindo com σ > 0
  (correção da tese de refúgio) e regressão de Kramers com **R² > 0,99**
  (`ln τ` e `ln t_int` vs `1/σ²`) — `gibbs` + `test_stochastic_branch.py`.

### 5.4 Riscos

- F2-2 global: sem regra da cadeia para Caputo, a monotonia global pode exigir
  hipóteses fortes (F convexa + coerciva já garantem o caso linearizado; o não
  linear é o risco).
- F2-3 m ≥ 3: pode não existir Ω_c (estabilidade incondicional) — o teste numérico
  decide antes da prova.
- F2-4: ~~difusão degenerada (σ·g) pode dificultar existência de π~~ **tratado
  (23/12):** a normalizabilidade ficou caracterizada exatamente (`σ < σ_crit`);
  para γ < 1 π não existe e o problema vira escape de primeira passagem (Kramers),
  que é o que `gibbs` mede.

---

*Documento vivo: atualizar a coluna Status de cada seção a cada fechamento e refletir
em `docs/roadmap-desenvolvimento.md` (F2-1…F2-4) e no `CONTINUITY.md`.*
