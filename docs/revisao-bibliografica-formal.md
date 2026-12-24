# Revisão bibliográfica formal — OTRA-γ

> **Status:** INICIADA 2026-12-24 · rodada 1 concluída (busca web, 8 frentes) ·
> rodadas 2+ pendentes (bases formais e revisão por pares — ver §6).
> Este documento é a fonte de verdade do enquadramento do projeto:
> **modelo de gradiente com três inspirações (Onsager, Prigogine, Odum)**,
> com "teorema" reservado aos resultados de fato provados.

---

## 1. Método (rodada 1)

| Campo | Valor |
|---|---|
| Data | 2026-12-24 |
| Meio | busca web em inglês (8 frentes, ~15 consultas) |
| Clusters | (i) modelo Hu-Cai/Physarum · (ii) dobra/colapso crítico · (iii) fracionário+redes · (iv) estocástico/Kramers · (v) Hodge/Betti em redes · (vi) formalização Lean de Lyapunov · (vii) máximo-potência vs Prigogine · (viii) bifurcações em redes adaptativas |
| Inclusão | trabalhos com modelo de condutância adaptativa, funcional de custo, bifurcação, ou ferramentas equivalentes às do projeto |
| Exclusão | trabalhos sem relação com redes de condutância/fluxo ou com as ferramentas citadas |
| **Limitação explícita** | **não** são bases formais (Scopus/WoS/IEEE Xplore) nem revisão por pares; ausência de equivalente **não prova** inexistência — confiança do veredito: moderada |

## 2. Prior art consolidada — o que o projeto NÃO inventa

| # | Item do projeto | Referência primária | Status |
|---|---|---|---|
| 1 | Modelo base: `E = dissipação + manutenção`, adaptação por gradiente de `E`, fontes Dirichlet | **Hu & Cai (2013)**, PRL 111, 138701 (≈200 citações); Tero et al. (2007/2010) | ✗ não-novo (núcleo do modelo) |
| 2 | Convergência / minimização do custo; Physarum → caminho mínimo | Bonifaci–Mehlhorn–Varma (2012); Tero et al. (2010) | ✗ não-novo |
| 3 | Estrutura de gradiente / Lyapunov para dinâmica de Physarum | Liero–Mielke–Peletier (2021), *An Entropic Gradient Structure in the Network Dynamics of a Slime Mold*, Entropy 13(8), 1385 | ✗ não-novo (conceito); o Teorema 1 do projeto é específico do modelo OTRA-γ |
| 4 | Existência de bifurcação em rede adaptativa: transcritical de ciclos (flutuações), **saddle-node/dobra** perto de configurações cíclicas, transição **discontínua collapse→NESS acima de drive crítico** | Winkler et al. (2017/2018); **Klemm & Martens (2024)**, Chaos 34(12), doi:10.1063/5.0226893; **Dhanuka, Flamholz, Murugan & Goyal (2025)**, arXiv:2506.22017 (*living circuits* — dobra/first-order em 3 nós, `µ_crit` por busca no simplex) | ✗ não-novo **como fenômeno**; ver §3 para o que difere |
| 5 | Análise de bifurcação + calibração de γ em redes Hu-Cai (motifs + redes reais) | **Klemm & Martens (2023)**, arXiv:2305.19401 | ✗ não-novo (método); γ_c exato ≠ análise numérica de motifs |
| 6 | Kramers com ruído multiplicativo | Hänggi et al. (2016), PRE 94, 012101 *(metadados dos autores a confirmar — §6)* | ✗ não-novo (fórmula); a aplicação ao OTRA-γ é nova |
| 7 | "Fracionário adia Hopf / amplia a região de estabilidade" (Matignon) | Matignon (1996); literatura de delays + ordem fracionária | ✗ não-novo como tendência; ver §3 (limiar fechado `α_min`) |
| 8 | Hodge Laplacian / Betti como ferramenta espectral | Lim (2020), SIAM Review 62(3) | ✗ não-novo (ferramenta) |
| 9 | Formalização em Lean de teoremas de Lyapunov | ControlLib (Gokhale, Pappas, Bullo, 2026); mcdoll/DynamicalSystems; google-deepmind formal-papers; SystemsAndControl-Lean4 | ✗ não-novo (método); a aplicação ao OTRA-γ é incomum, não pioneira |
| 10 | Princípio da potência máxima (Odum) vs produção mínima (Prigogine) como doutrinas **distintas e conflitantes** | Odum & Pinkerton (1955); Martyushev & Seleznev (2006); *What did Lotka really say?* (2011); Oecologia (crítica ao MPP) | ⚠ base do **novo enquadramento**: três inspirações, não unificação |

## 3. O que parece genuinamente original (rodada 1)

| ✓ | Contribuição | Por que | Ressalva |
|---|---|---|---|
| ✓ | **`E_c(G) = min_P min_I E_P(I)`** — limiar exato de dobra em redes gerais, com prova escrita e algoritmo (c=0 Dijkstra; c>0 enumeração) | Prior art (Klemm & Martens 2024; Dhanuka et al. 2025) encontra o limiar por **busca numérica** (simplex/motifs); não há equivalente da minimização fechada sobre caminhos | Ausência de evidência ≠ prova de inexistência; prova pendente de validação humana (§1.3 item 4) |
| ✓ | **Betti β₁ ↔ estabilidade** (Teorema 3: γ±1 por β₁/β₂, nº de laços prevê poda) | Não encontrado: vínculo entre cohomologia/Hodge e Hessian do funcional de Hu-Cai | A ferramenta (Hodge) é padrão; a **combinação** é a novidade |
| ✓ | **Pacote fracionário**: Prop. 2.2 (monotonia local) + `Ω_c(α)` com **limiar fechado `α_min = 0,8767`** | A tendência (Matignon) é conhecida; não foi encontrada aplicação a rede de condutância adaptativa com limiar fechado | Tendência qualitativa é conhecida; a novidade é o detalhamento |
| ✓ | **π ∝ g⁻²·e^(−βℱ) + Kramers validado (R² = 0,9988)** neste modelo | Aplicação nova; fórmula de Kramers é de terceiros | Resultado incremental |
| ✓ | **γ_e/c_e por aresta + Neumann/Thévenin + bacias** (§1.4–1.6) | Hu-Cai é Dirichlet puro, γ homogêneo | Extensão natural — "novo" incremental |
| ◐ | **Lean sem sorry + auditoria de axiomas na CI** | ControlLib etc. já formalizam Lyapunov em Lean | Engenharia de verificação, não descoberta matemática |

## 4. Veredito honesto (rodada 1)

> Não há descoberta paradigmática: o núcleo é **Hu-Cai (2013)** bem trabalhado.
> Existem **3–4 contribuições incrementais reais e defensáveis** (`E_c(G)` exato,
> Betti↔estabilidade, pacote fracionário com limiar fechado, verificação formal),
> do tipo de **seções fortes de um artigo** em física aplicada/redes — não de artigo fundacional.
>
> Consequência adotada (2026-12-24):
> 1. **Nome/enquadramento:** "modelo de gradiente com três inspirações (Onsager, Prigogine, Odum)" — sem "unificação" (título do artigo, README, resumo, submissão, anexos atualizados; rascunho inicial marcado como histórico).
> 2. **"Teorema" reservado** ao que está provado: Lyapunov (Teorema 1, condicional, Lean), identidade estacionária (Teorema 2, Lean), Hodge (Teorema 3), pontos críticos `E_c`/`V_c` (Teorema 4), Casimir/Hopf (Teorema 7). A extensão heterogênea do §1.4 foi rebaixada de "Teorema" para **Proposição** (argumento de extensão + verificação numérica, revisão humana pendente).

## 5. Mapa de consultas (rodada 1) — strings e achados

| Cluster | Strings principais | Achado-chave |
|---|---|---|
| Hu-Cai / gradiente | `gradient flow adaptive conductance network dissipation maintenance cost functional` | Hu-Cai 2013; artigo de revisão ODE/PDE (2018) |
| Dobra/colapso | `fold bifurcation adaptive conductance network extinction critical energy threshold` | **Dhanuka et al. 2025** (collapse→NESS, dobra); **Klemm & Martens 2024** (saddle-node); Frontiers 2017 (transcritical) |
| Fracionário | `fractional order Physarum Caputo derivative adaptation bifurcation` | **nenhum** equivalente a rede de condutância adaptativa; só aggregation/HH/redes neurais |
| Estocástico | `stochastic Hu Cai multiplicative noise stationary distribution Kramers escape` | Kramers multiplicativo (PRE 2016); Chaos 2024 (ruído em motifs) — sem `π ∝ g⁻²e^(−βℱ)` deste modelo |
| Hodge/Betti | `Hodge Laplacian cycles optimal transport network stability` | Lim 2020; aplicações a cérebro/redes — **nenhum** ao Hessian de Hu-Cai |
| Lean | `Lean 4 formalization Lyapunov theorem prover` | ControlLib, DynamicalSystems, formal-papers — Lyapunov já formalizado |
| Máxima potência | `maximum power principle Odum versus Prigogine minimum entropy production` | Doutrinas conflitantes; base para o enquadramento "três inspirações" |

## 6. Pendências (rodadas 2+)

- [ ] **Bases formais:** Scopus / Web of Science / IEEE Xplore — busca com as mesmas strings + citação inversa de Hu-Cai 2013 (citing articles).
- [ ] **Metadados a confirmar:** Hänggi et al. (2016) PRE 94, 012101; Winkler et al. (2017/2018); Liero–Mielke–Peletier (2021) — autores/volume completos antes de citar no `.bib`.
- [ ] **Citação inversa:** quem cita Hu-Cai 2013 e já tratou `E_c` crítico, Betti, ou fracionário (rodada 1 pegou só amostra).
- [ ] **Revisão por pares** — única validação que fecha a questão de originalidade.
- [ ] Ao concluir: alimentar `referencias.bib`, §5 do artigo e `docs/submissao-arxiv.md`.

## 7. Registro de mudanças (2026-12-24)

- Título do artigo (`.md` e `.tex`), README, `resumo-para-revisao.md`, `analise-trabalho.md`, `submissao-arxiv.md`, `papers/03-hodge-morse/artigo.md`, `anexos/matriz-laplaciana-hodge.md`: enquadramento "unificado" → **"gradiente com três inspirações"**.
- `anexos/rascunho-inicial.md`: nota editorial (histórico preservado).
- `papers/02-provas-formais/provas.md`: "lei não-linear unificada" → "lei não-linear comum".
- `docs/teoria-aberto…` §1.4: "Teorema" → **Proposição** (+ nota de status).
- `referencias.bib`: +3 entradas (Dhanuka et al. 2025; Klemm & Martens 2023; Klemm & Martens 2024).
