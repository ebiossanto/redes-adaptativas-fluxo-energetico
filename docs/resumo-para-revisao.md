# Resumo do Trabalho — Documento para Revisão

**Título:** Redes Adaptativas por Fluxo de Energia: um modelo de gradiente inspirado em Onsager, Prigogine e Odum, com teoremas de Lyapunov, índice de Morse de Hodge e bifurcações exatas

**Autor:** Euzébio Soares dos Santos
**Repositório:** https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico
**Data deste resumo:** 2026-11-28
**Propósito deste documento:** apresentar de forma consolidada o que o trabalho contém, seu estado de verificação e os pontos que merecem revisão — para apoiar a revisão crítica antes de qualquer submissão.

> **Nota de método (transparência):** as demonstrações e o código foram produzidos com apoio de IA e verificados numericamente. Isso **não substitui** revisão por pares nem formalização independente. Este documento existe justamente para tornar a revisão possível e rastreável.

---

## 1. Em uma página: o que o trabalho propõe

O trabalho parte de uma **única lei de adaptação** para condutâncias de uma rede resistiva descentralizada excitada por uma fonte de Thévenin:

```
τ · ġ_e = g_e · ( Δφ_e² − c − k · g_e^(γ−1) )
```

e mostra que essa lei é um **fluxo de gradiente** do funcional

```
F(g) = −J(g) + c·Σg + (k/γ)·Σg^γ
```

onde J é o co-conteúdo de Joule. A partir daí, **três tradições clássicas** — termodinâmica de processos irreversíveis (Onsager), estruturas dissipativas (Prigogine) e princípio da potência máxima (Odum) — são tomadas como **inspirações complementares de um mesmo modelo de gradiente**:

1. **Teorema 1 (condicional)** — para γ > 1, F é estritamente convexa; sob convexidade de −J, coercividade de F e minimizador interior (a provar por condição de contorno), toda condição inicial positiva converge ao único NESS (Lyapunov estrita).
2. **Teorema 2** — no NESS vale a **identidade estacionária geral** D = γ·C_γ + (1−γ)·c·Σg entre dissipação e custo. A "regra do meio" de Odum–Pinkerton (D = 2M) é **caso especial exato apenas para c = 0 e γ = 2**; para c > 0 vale D = 2M − c·Σg. Com potencial imposto, o NESS maximiza potência líquida (Odum/Jacobi); com corrente imposta, minimiza dissipação + manutenção (Thomson/Prigogine).
3. **Teorema 3** — o Hessiano em qualquer estacionário interior é congruente a `2Π̃ + (γ−1)I`, com Π̃ o projetor de Hodge (corte ⊕ ciclo); o **índice de Morse = β₁ = m − n + 1** (número de ciclos) quando −1 < γ < 1, com limiar exato em γ_c = 1 (γ = 1 degenerado; γ ≤ −1 sem garantia de índice).
4. **Teorema 4** — pontos críticos exatos: γ_c = 1 (laços); γ_c = (g_s·R−1)/(g_s·R+1) (modo de escala); **dobra** em E_c = (2√k/(1+γ))·[g_s(1−γ)/(1+γ)]^((γ−1)/2); **transcrítica** em V_c = N·√c.
5. **Proposições 5–6** — seta do tempo (Ḟ ≤ 0, sem órbitas periódicas) e **memória fracionária de Caputo** (relaxação em lei de potência t^(−α)).

**Correção importante que o trabalho faz:** o rascunho inicial (γ = 2, c = 0) **não possui bifurcações** — bifurcações exigem γ < 1, c > 0 ou impedância de fonte finita. E Prigogine não "maximiza dissipação" longe do equilíbrio (Glansdorff–Prigogine dão apenas uma desigualdade).

---

## 2. Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| `papers/01-paper-principal/artigo-completo.md` | **Artigo principal** (6 seções + verificação numérica + 18 referências) |
| `papers/02-provas-formais/provas.md` | Demonstrações em estilo SIAM (Teoremas 1 e 3 em detalhe) |
| `papers/03-hodge-morse/artigo.md` | Extensão alta dimensão: operador de Hodge, índice de Morse, dobra em redes gerais |
| `papers/04-computacao-resiliente/artigo.md` | Camada binária resiliente ("Super-Número"), índice R* = λ_adapt/λ_damage, RTL Verilog |
| `codigo/otra_unified.py` | Núcleo numérico: rede, fontes (Neumann/Dirichlet/Thévenin), 15 grupos de teste, figuras, `results.json` |
| `tests/` | 24 testes pytest (Teoremas 1–3, pitchfork, transcrítica, dobra — incl. dobra em redes gerais F2-1, c=0 e c>0 —, fracionário, Casimir/Hopf F2-3 + Matignon Ω_c(α), estocástico F2-4, §1.3 heterogêneos/Neumann/bacias) |
| `docs/` | Análise do trabalho, roadmap, **relatório de reprodução**, documento em linguagem simples |
| `lean_project/` | Prova de conceito Lean 4 (`Otra.lean`, núcleo puro): Teorema 2 formalizado sem `sorry`; **todos os 4 itens** do Teorema 1 com Mathlib (`Otra/Lyapunov.lean`, `Otra/Theorem1.lean`, `Otra/Convergence.lean`) sem `sorry` — ver §6 |
| `hardware/` | `resilient_r_star_block.v` + testbench (bloco R* em Verilog) |
| `referencias.bib` | 18 referências verificadas contra fontes primárias (2026-11-28) |
| `anexos/` | Rascunho inicial, notas de apoio (Hodge, linguagem segura) |

Projetos correlatos no mesmo espaço de trabalho: **Relações ecológicas** (formulação variacional do MPP/Odum, dados Ecobase/BioTIME) e **SYLVA ODUM** (simulador de ecossistema em Rust).

---

## 3. Os quatro eixos do trabalho

| Eixo | Documento | Conteúdo central |
|---|---|---|
| **A. Modelo OTRA-γ (gradiente com três inspirações)** | `papers/01` | Lei única, funcional F, Teoremas 1–4, Propostas 5–6, verificação numérica |
| **B. Provas formais** | `papers/02` | Demonstrações do Teorema 1 (convergência condicional) e Teorema 3 (espectro de Hodge–Morse) |
| **C. Extensão alta dimensão** | `papers/03` | Hessiano projetado por Hodge, índice de Morse, dobra em redes gerais, precisão ≤ 3e-9 |
| **D. Computação resiliente** | `papers/04` | Índice R* em hardware (Julia + Verilog RTL), ponte com a termodinâmica da informação (Landauer) |

---

## 4. Verificação numérica (estado atual)

O script `codigo/otra_unified.py` reproduz a tabela de verificação do artigo. **Relatório completo:** `docs/relatorio-reproducao.md`.

| Verificação | Resultado reproduzido | Estado |
|---|---|---|
| Teo. 1 — F nunca aumenta, 3 modos × 6 condições iniciais | `max_dF = 0.0` nos 3 modos; resíduo ≤ 1,7e-2 em T = 60 | ✅ |
| Teo. 2 — dissipação = k·Σg² | desvio ≤ 6e-9 nos 3 modos (identidade exata analiticamente) | ✅ |
| Teo. 3 — γ = 1,5, β₁ = 4 | autovalores 0,5 (×4) e 2,5 (×5); erro 2,8e-11 | ✅ |
| Teo. 3 — losango γ = 0,5 | −0,5 e 1,5 (×3); erro ≤ 4,1e-10 | ✅ |
| Teo. 3 — Thévenin γ = 0,7 | g_s·R = 0,19978; erro máx. 2,9e-9 | ✅ |
| Teo. 4(a) — pitchfork | assimetria 1 / 0,01 / 0 para γ < 1 / = 1 / > 1 | ✅ |
| Teo. 4(c) — dobra | E_c = 1,7548; biestabilidade e bacias conforme previsto | ✅ |
| Teo. 4(d) — transcrítica | erro ≤ 1,176e-4; V_c = N√c | ✅ |
| Prop. 6 — inclinações log-log | −0,915 / −0,712 / −0,495 (α = 0,9 / 0,7 / 0,5) | ✅ |

- **Suíte pytest:** `python -m pytest tests/` → **24 passed** (14 arquivos; os novos são `test_fold_general.py` e `test_fold_network_theorem.py`, da F2-1 c=0, em 12/12/2026, `test_casimir_hopf.py`, da F2-3, em 15/12/2026, `test_fold_cost.py`, da F2-1 c>0, em 21/12/2026, `test_stochastic_branch.py`, da F2-4, `test_matignon_fractional_hopf`, da extensão fracionária F2-3, e `test_sec13.py`, das extensões §1.3 (heterogêneos/Neumann/bacias), todos em 23/12/2026).
- **Precisão global:** ≤ 3e-9 nos espectros (pior caso: 2,9e-9).
- **Correção feita em 2026-11-28:** o teste da Prop. 6 estava com uma rede diferente da descrita no artigo; foi alinhado (losango/Neumann) e os números do artigo atualizados para os efetivamente reproduzidos.

---

## 5. Pontos fortes (para a revisão valorizar)

1. **Enquadramento como modelo de gradiente com três inspirações** — Onsager + Prigogine + Odum tomados como referências complementares de um único funcional F e de uma única lei (não como axiomas de uma unificação), com MPP e produção mínima tratados como faces dualistas interpoladas pela impedância da fonte.
2. **Resultados exatos, não apenas heurísticos** — convergência ao minimizador (sob hipóteses explícitas), identidade estacionária entre dissipação e custo (regra do meio no caso c = 0, γ = 2), espectro exato via Hodge, pontos críticos fechados.
3. **Verificação numérica rigorosa e agora rastreável** — 11/11 linhas da tabela do artigo reproduzidas, com relatório linha a linha.
4. **Correção de equívocos comuns** — "bifurcação de Prigogine" no rascunho inicial; interpretação de Prigogine; papel real de γ, c e g_s nas bifurcações.
5. **Ponte para hardware** — R* mapeável em RTL sem divisão (comparador de magnitude); testbench existente.
6. **Honestidade documentada** — `docs/analise-trabalho.md` lista explicitamente o que *não* está provado.

---

## 6. Limitações e itens em aberto

| Item | Status | Comentário |
|---|---|---|
| Dobra (saddle-node) em redes gerais (n > 2) | ✅ **Provado** | c = 0 (12/12/2026) + c > 0 (21/12/2026, §1.2 do doc de teoria) + extensões §1.4–§1.6 (23/12/2026: γ_e/c_e por aresta, Neumann + γ ≥ 1, bacias) — aguarda validação humana antes de citar no artigo |
| Fluxo fracionário não linear: Lyapunov, positividade (g > 0) | Aberto | Observado numericamente (g_min ≥ 0,629 na config. losango) |
| Acoplamento de Casimir (Ω ≠ 0): convergência, Hopf | ✅ **Fechado (F2-3)** | Modelo A estável ∀ m, Ω; modelo B com Ω_c = tr(DH)/tr(JDH); fracionário Ω_c(α) por Matignon (23/12/2026). Em aberto: dinâmica não linear perto de Ω_c |
| Versão estocástica (ruído multiplicativo) | ✅ **Fechado (F2-4, 23/12/2026)** | Lei `π ∝ g⁻²e^(−βℱ)`, normalizabilidade σ < σ_crit, Kramers R² = 0,9988 |
| Monotonia de F no fluxo fracionário contínuo | Não provada (global) | Local provada (Prop. 2.2, 18/12/2026); permanece aberta a global e a positividade g > 0 |
| **Formalização em Lean 4** | ✅ **Concluído** | Teorema 2 formalizado em núcleo puro (`lean_project/Otra.lean`, sem `sorry`); Teorema 1 com Mathlib: **todos os 4 itens** formalizados sem `sorry` — itens (1) e (3) em `Otra/Theorem1.lean`, item (2) em `Otra/Lyapunov.lean`, item (4) (coercividade, minimizador, convergência) em `Otra/Convergence.lean` (item F1-2) |
| Validação experimental em hardware | Não realizada | FPGA (`hardware/*.v`) simulado, não sintetizado |
| Referências | ✅ Concluído | `referencias.bib` verificado em 2026-11-28 (18 refs, 6 correções) |

---

## 7. Estado do projeto e pendências imediatas

**Fase 0 (consolidação): CONCLUÍDA** — commits `4abba38`…`c36844e` (F0-1..F0-7), **enviados ao GitHub** com CI verde (pytest + Lean + auditoria de axiomas).

**Fase 1 (parcial):** F1-1 ✅ (artigo `.md` + `.tex` + PDF de 15 pp. com 5 figuras), F1-4 ✅ (`documento-linguagem-simples.md`), F1-2 ✅ (Teorema 2 formalizado em Lean; **Teorema 1 completo** — itens 1–4 com Mathlib em `Otra/Theorem1.lean`, `Otra/Lyapunov.lean` e `Otra/Convergence.lean`, sem `sorry`), F1-3 ◐ (preparações de submissão prontas — `docs/submissao-arxiv.md`).

Pendências em aberto:

1. **Submissão arXiv (F1-3)** — revisão humana do PDF, afiliação/e-mail e endorsement (ação do autor; ver `docs/submissao-arxiv.md` §4–5).
2. **Publicação PyPI** (`twine upload dist/*` — pacote `otra` 0.1.0 já buildado).
3. **Versão em inglês** do artigo para submissão a periódico (F1-3).

---

## 8. Roteiro de revisão sugerido

Para o revisor, nesta ordem:

1. **§3 do artigo principal** — os enunciados dos Teoremas 1–4: hipóteses estão completas? (ex.: unicidade do minimizador, condição de interior, papel de c = 0 no Teorema 3)
2. **`papers/02`** — as demonstrações: o uso do lema de Barbalat e a coercividade estão corretos e completos?
3. **Teorema 4(c) e 4(d)** — os pontos críticos fechados: conferir as contas de F′ = F″ = 0 e da cadeia em série.
4. **Prop. 6** — a passagem de E_α(−λt^α) para a lei de potência e o escopo da limitação numérica (§4 do artigo).
5. **Referências** — `referencias.bib` já está verificado, mas convém checar *pertinência* e completude (ex.: faltam referências a trabalhos recentes de redes adaptativas/Physarum?).
6. **Eixo D (computação resiliente)** — integração conceitual com OTRA-γ ainda não formalizada (oportunidade de pesquisa, não erro).
7. **Redação** — o artigo está em PT-BR; para submissão internacional, decidir tradução e conferir terminologia.

---

*Documento gerado em 2026-11-28 a partir de `artigo-completo.md`, `docs/analise-trabalho.md`, `docs/relatorio-reproducao.md` e `docs/roadmap-desenvolvimento.md`. Atualizar após cada fase do roadmap.*
