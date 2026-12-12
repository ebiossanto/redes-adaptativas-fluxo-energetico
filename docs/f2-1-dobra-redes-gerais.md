# F2-1 — Dobra (saddle-node) em redes gerais, γ < 1

**Status:** resultado exato para caminhos em série + **conjectura com evidência numérica** para redes gerais.
Não é uma prova para redes gerais. Reprodução: `python codigo/otra_unified.py foldG` e `pytest tests/test_fold_general.py`.

## 1. Setup

Lei de adaptação do artigo, fonte de Thévenin (E, g_s), γ < 1, custo linear c = 0:

τ ġ_e = g_e (Δφ_e² − k g_e^{γ−1}).

Com γ < 1 o estado nulo é sempre atrator (extinção em tempo finito), então a "dobra" é o menor E para o qual existe um equilíbrio **não nulo**.
Para um canal único: g_c = g_s(1−γ)/(1+γ), E_c = 2√k/(1+γ) · g_c^{(γ−1)/2} (Teorema 4c, já no artigo).

## 2. Resultado exato — caminho de L arestas em série

Em série a mesma corrente I atravessa todas as arestas; a estacionariedade Δφ_e = I/g_e, Δφ_e² = k g_e^{γ−1} dá I² = k g_e^{γ+1}, logo **todas as g_e são iguais**. Com a fonte, E = I/g_s + L·I/g, ou

E(g) = √k · g^{(γ−1)/2} · (L + g/g_s).

dE/dg = 0 ⇒ **g_c(L) = L·g_s(1−γ)/(1+γ)** e

**E_c(L) = L^{(1+γ)/2} · E_c(1).**

O ramo com dE/dg > 0 (g > g_c) é o estável (mesmo critério do canal único; para L > 1 a estabilidade foi confirmada numericamente, não demonstrada).

## 3. Conjectura para redes gerais

> **Conjectura (dobra de rede).** Para γ < 1, fonte de Thévenin e arestas com mesmos (k, c = 0), o menor E com equilíbrio não nulo é a dobra do **caminho s–t mais curto**: E_c(G) = L_min^{(1+γ)/2} · E_c(1). Acima desse valor o equilíbrio estável tem suporte apenas nesse caminho (vence-o-vencedor).

**Intuição.** Caminhos paralelos competem como no pitchfork de γ < 1 (assimetria total). O ramo simétrico com vários caminhos ativos existe, mas é instável à quebra de simetria. No losango, por exemplo, o ramo simétrico tem E_c = 3,5095 (κ = 1, queda por aresta f = ½), enquanto um único caminho de 2 arestas já sobrevive a partir de E_c = 2,9512.

## 4. Evidência numérica (γ = 0,5, k = g_s = 1; dinâmica completa)

| Grafo | caminhos | L_min | E_c previsto | abaixo de 0,995·E_c (9 CIs) | g* acima (1,005·E_c) vs teoria | arestas fora do caminho |
|---|---|---|---|---|---|---|
| canal | 1 | 1 | 1,75477 | todas extintas | erro rel. < 1e-4 | — |
| losango | 2 | 2 | 2,95115 | todas extintas | idem | podadas |
| Wheatstone (5 arestas) | 4 | 2 | 2,95115 | todas extintas | idem | podadas |
| theta (8 arestas) | 4 | 3 | 4,00000 | todas extintas | idem | podadas |

Bissecção independente por caminho (exploração, não no teste): limiares numéricos 2,9508 / 3,9994 / 4,9622 / 5,8659 para L = 2, 3, 4, 5 contra 2,9512 / 4,0000 / 4,9632 / 5,8674 previstos (viés ~1e-4 por tempo de integração finito, T = 400). Com 6 CIs aleatórias de suporte pleno por grafo, nenhuma sobreviveu abaixo do valor previsto.

## 5. O que falta

1. **Prova do limite inferior** (nenhum equilíbrio não nulo para E < E_c(L_min)); o teste só amostra condições iniciais.
2. **Estabilidade do ramo em série para L > 1** (autovalores do Hessiano reduzido).
3. **Arestas heterogêneas** (k_e, c_e diferentes): o caminho relevante deixa de ser o mais curto em número de arestas e passa a ser o de menor E_c(P) ponderado — verificar numericamente.
4. Modos Neumann/Dirichlet e c > 0 (a transcrítica de c > 0 muda a estrutura).
