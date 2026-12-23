# F2-1 — Dobra (saddle-node) em redes gerais, γ < 1

**Status (2026-12-12):** teorema **demonstrado** para c = 0, γ ∈ (0,1), fonte de Thévenin, arestas com k_e > 0 arbitrários e topologia arbitrária.
**Extensão c > 0 (2026-12-21):** teorema completo em `docs/teoria-aberto-desenvolvimento-continuidade.md` §1.2 — a dobra persiste, `E_c(G) = min_P min_I E_P(I)` (sem Dijkstra), estabilidade `H ≻ 0 ⟺ I > I*`; verificação em `tests/test_fold_cost.py`.
Verificação numérica independente: `python codigo/otra_unified.py foldG foldH` · `pytest tests/test_fold_general.py tests/test_fold_network_theorem.py`.
A prova abaixo foi escrita por Claude. **Revisão técnica (12/12/2026):** §3.1–§3.3 conferidos item a item contra a derivação (lei de aresta `|Δφ| = k^a |i|^{−b}`, telescoping com `i_e ≤ I`, minimização de `I/g_s + K I^{−b}`, existência via `E(I)`, Hessiano `diag(d_e) − (2I²/D)vvᵀ` e redução a `s < (1+γ)/((1−γ)g_s)`, autovalor único negativo no ramo `I < I*`) — sem divergência. **Ainda assim, validações humana e de publicação seguem pendentes.**

## 1. Setup e notação

Lei de adaptação: τ ġ_e = g_e (Δφ_e² − c − k_e g_e^{γ−1}), com c = 0, fonte de Thévenin (E, g_s), potencial φ_t = 0, corrente da fonte I = g_s (E − φ_s).
Constantes: **a = 1/(1+γ)**, **b = (1−γ)/(1+γ) ∈ (0,1)**.
Para o canal único, o artigo (Teorema 4c) dá g_c = g_s(1−γ)/(1+γ) e E_c = 2√k/(1+γ) · g_c^{(γ−1)/2}.

Com γ < 1 as arestas extintas (g_e = 0) permanecem extintas e são sempre admissíveis num equilíbrio (∂F/∂g_e = +∞ em 0). Um **equilíbrio não nulo** é um g ≥ 0 com conjunto ativo A = {g_e > 0} ≠ ∅, potenciais de Kirchhoff em A e Δφ_e² = k_e g_e^{γ−1} para e ∈ A. A "dobra" da rede é o menor E para o qual existe um equilíbrio não nulo.

## 2. Resultado

**Teorema.** Defina o "comprimento" de um caminho simples P de s a t por K_P = Σ_{e∈P} k_e^{1/(1+γ)} e K_min = min_P K_P (Dijkstra com pesos w_e = k_e^{1/(1+γ)}). Seja

h(K) = I*(K)·(1+b)/(b g_s), onde I*(K) = (b K g_s)^{1/(1+b)}.

1. **(Limite inferior)** Todo equilíbrio não nulo tem E ≥ h(K_min).
2. **(Exatidão)** Para E ≥ h(K_min) existe equilíbrio não nulo com suporte exatamente num caminho de comprimento K_min; em E = h(K_min) o caminho está na sua dobra.
3. **(Estabilidade)** No caminho P, o equilíbrio é estável (Hessiano de F positivo definido) se e só se I > I*(K_P), isto é, Σ_{e∈P} 1/g_e < (1+γ)/((1−γ) g_s). Arestas fora do caminho são extintas em tempo finito.

Portanto **E_c(G) = h(K_min)**. Casos particulares: com k_e ≡ k, K_P = L k^{1/(1+γ)} e E_c(G) = L_min^{(1+γ)/2} · E_c(canal), onde L_min é o menor número de arestas de um caminho s–t (resultado numérico anterior, agora demonstrado). Com k_e heterogêneos o caminho ótimo **não** é o de menos arestas (§4).

## 3. Prova

### 3.1 Lei de aresta

Para e ∈ A, Δφ_e ≠ 0 (senão g_e^{1−γ} = k_e/Δφ_e² seria infinito). De g_e = (k_e/Δφ_e²)^{1/(1−γ)} e |i_e| = g_e|Δφ_e|:

|i_e| = k_e^{1/(1−γ)} |Δφ_e|^{−(1+γ)/(1−γ)}, ou equivalentemente **|Δφ_e| = k_e^a |i_e|^{−b}.**

A queda de potencial é função **decrescente** da corrente (resistência diferencial negativa).

### 3.2 Limite inferior (item 1)

* Se I = 0, os potenciais seriam constantes em cada componente de A, logo Δφ_e = 0, contradição. Então I > 0 e s, t estão na mesma componente de A. Como I > 0 vale φ_s = E − I/g_s < E, e φ_s = φ_t + Σ_{e∈P} Δφ_e = Σ_{e∈P} Δφ_e > 0.
* Oriente cada aresta ativa do maior para o menor potencial (possível pois Δφ_e ≠ 0). O grafo orientado D é **acíclico** (o potencial é uma ordem estrita) e as correntes i_e = g_e|Δφ_e| são positivas ao longo da orientação.
* A lei de Kirchhoff vale em todo nó exceto s (injeção I) e t (retirada I). Um fluxo acíclico de s a t com valor I decompõe-se em caminhos dirigidos s→t com pesos positivos somando I. Logo existe um caminho dirigido **simples** P ⊂ A e **0 < i_e ≤ I** para toda e ∈ A.
* Ao longo de P as quedas são positivas e telescopam: φ_s − φ_t = Σ_{e∈P} Δφ_e = Σ_{e∈P} k_e^a i_e^{−b} ≥ I^{−b} K_P ≥ I^{−b} K_min (usando i_e ≤ I e b > 0).
* Assim E = I/g_s + (φ_s − φ_t) ≥ I/g_s + K_min I^{−b} ≥ min_{I>0}[I/g_s + K_min I^{−b}]. A derivada se anula em I^{1+b} = b K_min g_s, e o valor mínimo é h(K_min). ∎

### 3.3 Exatidão e estabilidade (itens 2 e 3)

**Existência.** Num caminho P em série a corrente é comum e, por 3.1, Δφ_e = k_e^a I^{−b}; então

E(I) = I/g_s + K_P I^{−b},

contínua, → ∞ em I → 0⁺ e em I → ∞, com mínimo h(K_P) em I*. Para E ≥ h(K_P) há raízes I₋ ≤ I* ≤ I₊. Com g_e = (I²/k_e)^a vale Δφ_e² = (I/g_e)² = k_e g_e^{γ−1}, e as demais arestas (g = 0) são admissíveis. Escolhendo P com K_P = K_min obtém-se o item 2.

**Hessiano.** No suporte P, F(g) = −J + Σ k_e g_e^γ/γ com J = E²/(s + 1/g_s), s = Σ 1/g_e (resistência série). Com D = s + 1/g_s e I = E/D: J′(s) = −I², J″(s) = 2I²/D, ∂s/∂g_e = −1/g_e², ∂²s/∂g_e² = 2/g_e³. Usando I² = k_e g_e^{γ+1} no equilíbrio,

H = diag(d_e) − (2I²/D) v vᵀ, d_e = (1+γ) k_e g_e^{γ−2} > 0, v_e = g_e^{−2}.

Pelo lema do determinante, H > 0 ⇔ 1 − (2I²/D) Σ v_e²/d_e > 0. Como Σ v_e²/d_e = s/((1+γ) I²), a condição vira (1+γ)(s + 1/g_s) > 2s, isto é, s < (1+γ)/((1−γ) g_s). Com s = Σ (k_e/I²)^a = K_P I^{−(1+b)}, isso equivale a I^{1+b} > b K_P g_s, ou seja **I > I***. O ramo I₊ é estável; o ramo I₋ tem exatamente um autovalor negativo.
Como τ ġ_e = −g_e ∂F/∂g_e é um fluxo de gradiente (F é função de Lyapunov, Teorema 1 item 2), Hessiano positivo definido implica estabilidade assintótica entre arestas ativas.

**Arestas extintas.** Com x_e = g_e^{1−γ}, ẋ_e = (1−γ)(x_e Δφ_e² − k_e), e Δφ_e é limitado perto do equilíbrio; para x_e pequeno ẋ_e < 0, então a aresta se extingue em tempo finito. ∎

### 3.4 Observações

* **Ramo simétrico:** o losango com as duas rotas ativas e iguais existe a partir de E = 3,5095, mas é instável à quebra de simetria; a rota única sobrevive a partir de 2,9512 (consistente com o pitchfork de γ < 1).
* **Dirichlet (g_s → ∞):** h(K) ∝ g_s^{−b/(1+b)} → 0; não há dobra, coerente com o artigo.
* O teorema mostra que a dobra da rede é um problema de **caminho mínimo**, calculável em O(m log n).

## 4. Verificação numérica (dinâmica completa, γ = 0,5, g_s = 1)

Abaixo de 0,99·E_c (caminho ótimo + 3 CIs de suporte pleno) todas as condições iniciais colapsam. Acima de 1,02·E_c a CI do caminho ótimo converge ao ramo estável teórico (erro relativo < 1e-4) com as demais arestas podadas.

| Grafo | arestas | caminho ótimo (nº de arestas) | caminho de menos arestas (nº) | E_c (teoria) | E_c se fosse o de menos arestas |
|---|---|---|---|---|---|
| `hetero_trap` (rota de 2 arestas com k = 4; rota de 3 arestas com k = 0,25; aresta cruzada k = 1) | 6 | 3 | 2 | **2,0000** | 5,9023 |
| aleatório 1 (k log-normal) | 11 | 2 | 2 | 3,0720 | 3,4969 |
| aleatório 2 | 11 | 3 | 3 | 4,3935 | = |
| aleatório 3 | 11 | 1 | 1 | 1,3033 | = |
| aleatório 4 | 11 | 2 | 2 | 2,9916 | = |
| grafos homogêneos (canal, losango, Wheatstone, theta) | 1–8 | L_min | L_min | 1,7548 · L_min^{3/4} | = |

Além disso, o Hessiano numérico de F nos ramos I₊ e I₋ confirma o critério de estabilidade para caminhos homogêneos e heterogêneos (`test_path_hessian_stability`).

## 5. O que continua em aberto

1. ~~**c > 0** (custo linear)~~ — **FECHADO (2026-12-21):** ver `docs/teoria-aberto-desenvolvimento-continuidade.md` §1.2 (lei de aresta `(φ²−c)φ^{γ−1} = ki^{γ−1}`, `E_c(G) = min_P min_I E_P(I)`, estabilidade via lema de singularidade). Nota: o (★) da nota c > 0 anterior tinha expoente `1−γ` — corrigido para `γ−1`.
2. ~~**γ_e diferentes por aresta** e **c_e heterogêneos**~~ — **FECHADO (2026-12-23):** `docs/teoria-aberto §1.4` (lei `(★_e)` por aresta, `E_c(G) = min_P E_c(P)` mantido, regime γ_e ≥ 1 com limiar fechado) + chave `sec13`.
3. ~~**Bacias de atração**~~ — **FECHADO (2026-12-23):** `docs/teoria-aberto §1.6` (grade 12×12, exatamente 2 atraidores, `F` Lyapunov, `F(0)` não particiona bacias, sela `I−` separa) + `fig8_basins`.
4. Modo **Neumann** (corrente imposta) e **γ ≥ 1** — ~~não cobertos aqui~~ **FECHADO (2026-12-23):** `docs/teoria-aberto §1.5` (cadeia sem dobra para todo `I`, losango bistável, Thevenin γ ≥ 1 com `E_c = Σ√(c+k)`/`Σ√c`).
5. Revisão humana da prova. A decomposição de fluxo acíclico em 3.2 e a conta do Hessiano em 3.3 foram conferidas na revisão técnica de 12/12/2026 (ver nota de status); falta o aval humano antes de citar o teorema no artigo.
