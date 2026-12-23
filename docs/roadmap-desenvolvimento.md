# Roadmap de Desenvolvimento — Ideias Organizadas

Este documento organiza as ideias de desenvolvimento do trabalho em fases, do curto ao longo prazo, com entregas e responsáveis sugeridos.

---

## Fase 0 — Consolidação e reprodução (0–2 meses)

**Objetivo:** deixar o código reproduzível e os resultados verificáveis por terceiros.

> **Status (2026-11-28):** F0-1 ✅ (artefatos removidos; `test_fractional` alinhado à config. losango/Neumann do artigo) · F0-2 ✅ (`docs/relatorio-reproducao.md` — 11/11 linhas da tabela do artigo reproduzidas) · F0-3 ✅ (`referencias.bib` verificado contra fontes primárias) · F0-4 ✅ (9 testes pytest, incluindo `test_theorem_2.py` novo) · F0-5 ✅ (figuras PNG/SVG) · F0-6 ✅ (correções P0 da revisão do Teorema 2: enunciado geral + corolários, separação J_D/D_N/Thévenin, índice de Morse −1<γ<1) · F0-7 ✅ (redação condicional do Teorema 1).

| ID | Atividade | Entrega | Prioridade | Status |
|----|-----------|---------|------------|--------|
| F0-1 | Limpar e comentar `otra_unified.py`; garantir execução sem dependências externas pesadas | Script rodando sozinho, saída em `results.json` | Alta | ✅ |
| F0-2 | Reproduzir todos os números da Tabela de Verificação (Teoremas 1–4, Prop. 6) | Relatório de reprodução (Markdown) | Alta | ✅ `docs/relatorio-reproducao.md` |
| F0-3 | Conferir e corrigir referências bibliográficas (volumes, páginas, anos) | `referencias.bib` revisado | Alta | ✅ 18 refs verificadas |
| F0-4 | Adicionar testes automatizados (pytest) para os teoremas numéricos | Suite de testes com assert ~1e-9 | Média | ✅ 9 testes |
| F0-5 | Gerar figuras vetoriais (Figs. 1–5) a partir do script | Pasta `papers/01-paper-principal/figuras/` | Média | ✅ |
| F0-6 | Aplicar correções P0 do documento de revisão do Teorema 2 (identidade geral, caso c=0 γ=2, separação de condições de contorno, faixa do índice de Morse) | Artigo, provas, testes e `results.json` coerentes | Alta | ✅ `docs/relatorio-reproducao.md` §3.10 |
| F0-7 | Redigir o Teorema 1 como convergência condicional (convexidade de −J, coercividade e minimizador interior a provar por condição de contorno) | Artigo e `provas.md` coerentes | Alta | ✅ `provas.md` §2.6 |

---

## Fase 1 — Formalização e consolidação do modelo principal (2–6 meses)

**Objetivo:** transformar o rascunho em artigo consolidado de aprendizagem/conclusão. (O objetivo original de submissão foi encerrado por decisão do autor em 18/12/2026: sem arXiv/periódico; terminar e aprender.)

| ID | Atividade | Entrega | Prioridade | Status |
|----|-----------|---------|------------|--------|
| F1-1 | Redigir artigo completo baseado em `01-paper-principal` (Resumo, Intro, Modelo, Resultados, Discussão, Referências) | `papers/01-paper-principal/artigo-completo.md` (e .tex) | Alta | ✅ `.md` + `.tex` + PDF (15 pp., 5 figuras em PDF), compilado sem erros (TinyTeX, 2026-11-29) |
| F1-2 | Formalizar Teorema 1 em verificador de teoremas (Lean 4 / Mathlib) como prova de conceito | Projeto Lean no repositório | Média | ✅ Teorema 2 em núcleo puro (`Otra.lean`, sem `sorry`) **+ Mathlib `v4.36.0-rc2` habilitado** e **todos os 4 itens** do Teorema 1 formalizados sem `sorry` — item (2) em `Otra/Lyapunov.lean`, itens (1) e (3) em `Otra/Theorem1.lean`, item (4) em `Otra/Convergence.lean` (coercividade, existência/unicidade do minimizador, convergência `tendsto_atTop_of_dissipation`) |
| F1-3 | ~~Submeter o artigo a periódico / arXiv~~ | — | — | ✕ Fora de escopo por decisão do autor (18/12/2026); preparativos em `docs/submissao-arxiv.md` ficam como registro histórico |
| F1-4 | Escrever documento em linguagem simples para divulgação | `docs/documento-linguagem-simples.md` | Alta | ✅ Atualizado com estado real (referências verificadas, Teorema 1 condicional, comandos de reprodução, CI e prova Lean) |

---

## Fase 2 — Extensões teóricas em aberto (6–12 meses)

**Objetivo:** resolver os itens marcados como "Aberto" no trabalho.

> **Status (2026-12-23):** desenvolvimento e continuidade em
> `docs/teoria-aberto-desenvolvimento-continuidade.md`. **F2-3 FECHADO** — modelo A
> (Onsager `−(D+ΩA)∇F`): teorema de estabilidade incondicional (qualquer m, Ω) + LaSalle;
> modelo B (`−(I−ΩJ)D∇F`): Hopf exato `Ω_c = tr(DH)/tr(JDH)` verificado
> (6,000 p/ k=[1,2]; Re(λ)|_{Ω_c} = 2,2e−16) com `tests/test_casimir_hopf.py`.
> **Extensão fracionária FECHADO (2026-12-23)** — Ω_c(α) por Matignon (§3.4):
> a ordem fracionária **adia** o Hopf (Ω_c(α) ≥ Ω_c(1): 6,000 → 10,16 → 32,13 → ∞),
> α_min = 0,8767 (abaixo dele estável para todo Ω), modelo A preservado —
> bloco `matignon` + `fig7_matignon_frac`.
> **F2-2 FECHADO** — Proposição 2.2 provada (monotonia local de F no fluxo de Caputo
> linearizado, lemma de ortogonalidade dos autovetores de `MH` e assíntota `t^(−2α)`)
> + bloco `prop22` na chave `frac` + `tests/test_fractional.py` estendido.
> **F2-1 (c > 0) FECHADO** — teorema completo em `docs/teoria-aberto §1.2`: a dobra
> persiste com custo linear (`E_c(G) = min_P min_I E_P(I)`), estabilidade `H ≻ 0 ⟺ I > I*`
> via lema de singularidade, `E_c` crescente em c — chave `foldC` + `tests/test_fold_cost.py`.
> **F2-4 FECHADO (2026-12-23)** — lei estacionária corrigida `π(g) ∝ g⁻²e^(−βℱ)`
> (a forma `g⁻¹e^{−βF}` do enunciado não satisfaz Fokker-Planck), normalizabilidade
> `σ < √(2(E²−c)/τ)`, extinção γ<1 persiste com σ>0, Arrhenius Kramers
> (R² = 0,9988) — chave `gibbs` + `tests/test_stochastic_branch.py`.
> **Fila §5.1 CONCLUÍDA (2026-12-23)** — os quatro itens F2-1…F2-4 fechados;
> **extensões §1.3 FECHADAS (2026-12-23)** — γ_e/c_e heterogêneos (§1.4), Neumann +
> γ ≥ 1 (§1.5) e bacias de atração (§1.6) com chave `sec13` + `tests/test_sec13.py`
> + `fig8_basins`; restam §3.6 dinâmica não linear perto de Ω_c, a validação humana
> do F2-1 e a ponte modelo↔Lean.
> **Nenhum outro item fechado.**

| ID | Atividade | Entrega | Prioridade |
|----|-----------|---------|------------|
| F2-1 | Provar a dobra (saddle-node) para redes gerais (n > 2), usando redução por simetria + continuação numérica | Seção no paper ou anexo técnico | Média — ◐ **Provado c = 0 (2026-12-12) + c > 0 (2026-12-21):** c = 0: E_c(G) = h(K_min), Dijkstra com pesos k_e^(1/(1+γ)) (`docs/f2-1-dobra-redes-gerais.md` §3, revisão técnica 12/12; aguarda validação humana). **c > 0: teorema completo em `docs/teoria-aberto §1.2`** — lei de aresta (★) `(φ²−c)φ^{γ−1} = ki^{γ−1}`, funcional `E(I)` estritamente convexo, `E_c(G) = min_P min_I E_P(I)`, estabilidade `H ≻ 0 ⟺ I > I*` (lema de singularidade), `E_c` crescente em c — chave `foldC` + `tests/test_fold_cost.py` (3 grafos).
> **Extensões §1.3 FECHADAS (2026-12-23):** γ_e/c_e por aresta (`§1.4`, `E_c(G) = min_P E_c(P)` mantido, regime γ_e ≥ 1 sem dobra), Neumann + γ ≥ 1 (`§1.5`, cadeia sem dobra, losango bistável, Thevenin γ ≥ 1 com limiar fechado) e bacias (`§1.6`, grade 12×12, `F` Lyapunov, sela `I−` separa) — chave `sec13` + `tests/test_sec13.py` + `fig8_basins`. Pendente: revisão humana |
| F2-2 | Provar dissipação de F no fluxo fracionário de Caputo não linear e positividade (g > 0) | Proposição formal + teste numérico | Média — ◐ **Monotonia local PROVADA (2026-12-18):** Proposição 2.2 em `docs/teoria-aberto-desenvolvimento-continuidade.md` §2.2 (solução exata, lemma `vᵢᵀHvⱼ = 0` p/ λᵢ ≠ λⱼ, soma de `E_α²` decrescentes, assíntota `t^(−2α)`) + bloco `prop22` da chave `frac` + `tests/test_fractional.py`. Em aberto: monotonia **global** (não linear) e positividade g > 0 |
| F2-3 | Estudar acoplamento de Casimir (Ω ≠ 0): convergência e bifurcação de Hopf (critério de Matignon) | Análise de estabilidade | ✅ **FECHADO (2026-12-15):** teorema (modelo A estável ∀ m, Ω — sem Hopf em Onsager) + Hopf exato no modelo B (`Ω_c = tr(DH)/tr(JDH)`, verificado) — `docs/teoria-aberto-desenvolvimento-continuidade.md` §3 + `tests/test_casimir_hopf.py`. **Fracionário fechado (2026-12-23):** Ω_c(α) por Matignon (§3.4) — a ordem fracionária **adia** o Hopf (Ω_c(α) ≥ Ω_c(1)), α_min = 0,8767, modelo A preservado — bloco `matignon` + `fig7`. Em aberto: dinâmica não linear perto de Ω_c |
| F2-4 | Desenvolver versão estocástica (ruído multiplicativo) e selecionar ramos para γ < 1 | Simulações estocásticas | ✅ **FECHADO (2026-12-23):** modelo `σ·g·dW` + transformação log; **correções**: lei estacionária `π(g) ∝ g⁻²e^(−βℱ(g))` com `ℱ = ∫F'/g` (a do doc `g⁻¹e^{−βF}` não satisfaz Fokker-Planck), normalizabilidade `σ < σ_crit` p/ γ>1, extinção γ<1 **persiste** com σ>0 (não há refúgio pelo ruído); Kramers no escape do ramo interior: `ln τ` vs `1/σ²` **R² = 0,9988** — `docs/teoria-aberto §4.2`, chave `gibbs` + `tests/test_stochastic_branch.py` |

---

## Fase 3 — Validação experimental e hardware (12–18 meses)

**Objetivo:** levar o modelo da simulação ao mundo físico.

| ID | Atividade | Entrega | Prioridade |
|----|-----------|---------|------------|
| F3-1 | Implementar a rede de microcontroladores (nós físicos) com borda distribuída | Prototipo de hardware | Média |
| F3-2 | Implementar a RPU (Unidade de Co-processamento de Resiliência) em FPGA usando `hardware/resilient_r_star_block.v` | Bitstream FPGA + testbench passando | Média — ◐ **Parcial (2026-12-12):** bug de overflow corrigido; bitstream iCE40UP5K gerado (126 LC, Fmax ≈ 35 MHz) e simulação pós-síntese idêntica ao modelo dourado — ver `docs/fpga-sintese-rpu.md`. Pinagem conferida com o PCF público da iCEBreaker (CLK 35, LEDR_N 11, LEDG_N 37). **Não testado em placa** |
| F3-3 | Medir convergência ao NESS e comparação com predições do modelo | Relatório experimental | Baixa |
| F3-4 | Comparar com dados ecológicos empíricos (ex.: redes tróficas Ecopath/Ulanowicz) | Artigo de validação empírica | Baixa |

---

## Fase 4 — Integração e ecossistema (18+ meses)

**Objetivo:** unir os eixos em uma plataforma coerente.

| ID | Atividade | Entrega | Prioridade |
|----|-----------|---------|------------|
| F4-1 | Acoplar métrica de resiliência R* à dinâmica de condutâncias g_e (computação resiliente como substrato da rede adaptativa) | Modelo integrado OTRA-γ + RPU | Baixa |
| F4-2 | ~~Publicar biblioteca Python no PyPI~~ | Pacote só local | ✕ Fora de escopo (18/12/2026) |
| F4-3 | Integrar com o simulador SYLVA ODUM (ecossistema regenerativo) | Ligação entre modelos | Baixa |

---

## Métricas de sucesso sugeridas

- Precisão numérica mantida em ≤ 3e-9 nos espectros (pior caso observado: 2,9e-9).
- Todos os teoremas possuem pelo menos um teste automatizado.
- Artigo consolidado, coerente com código, Lean e estado declarado de cada resultado (sem meta de publicação, decisão de 18/12/2026).
- Pelo menos uma validação em hardware (simulação Verilog ou microcontroladores).
