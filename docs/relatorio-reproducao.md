# Relatório de Reprodução — Tabela de Verificação do Artigo (F0-2)

**Data:** 2026-11-28
**Comando:** `python codigo/otra_unified.py` (execução completa: A, B, T2, pitch, chain, fold, C, frac)
**Arquivo de saída:** `codigo/results.json`
**Comparação:** Tabela §4 "Verificação numérica" de `papers/01-paper-principal/artigo-completo.md`

---

## 1. Resumo executivo

| Status | Itens |
|--------|-------|
| ✅ Reproduzido | 11 de 11 linhas da tabela do artigo (Prop. 6 alinhada em 2026-11-28 — ver §3.9; correções P0 do Teorema 2 — ver §3.10) |
| ⚠️ Reproduzido com ressalva de precisão | 1 linha (Teo. 2 — ver §3.2) |

**Conclusão:** todos os resultados numéricos do artigo são reproduzíveis pelo script atual. A única divergência encontrada (Prop. 6) foi **corrigida**: `test_fractional` foi alinhado à configuração losango/Neumann descrita no artigo, e os números do artigo foram atualizados para os efetivamente reproduzidos (§3.9).

---

## 2. Comparação linha a linha

### Teorema 1 — Lyapunov / convergência condicional (`theorem_A`)

| Artigo afirma | Reproduzido | Status |
|---|---|---|
| F(t) em 3 modos × 6 condições iniciais (7 nós, 12 arestas) | `neumann`, `dirichlet`, `thevenin`; 6 `g0` por modo; n=7, m=12 | ✅ |
| Maior aumento de F = 0 | `max_dF_dt_positive = 0.0` nos 3 modos | ✅ |
| Convergência ao minimizador | `max_dist_to_minimizer` = 0,01658 (neumann) / 0,01658 (dirichlet) / 0,01658 (thevenin) | ⚠️ ver §3.1 |

### Teorema 2 — Regra do meio (extraído de `theorem_A`, grafo 7 nós / 12 arestas)

| Artigo afirma | Reproduzido (`P_diss` vs `k·Σg²`) | \|Δ\| | Status |
|---|---|---|---|
| Igualdade exata em Neumann | 0,9141781152395959 vs 0,9141781115346237 | 3,7e-9 | ⚠️ ver §3.2 |
| Igualdade exata em Dirichlet | 1,3089032281546515 vs 1,30890322272915 | 5,4e-9 | ⚠️ ver §3.2 |
| Igualdade exata em Thevenin | 0,3871970277829272 vs 0,387197027952852 | 1,7e-10 | ⚠️ ver §3.2 |

*Nota (2026-12-10): o `P_diss` do Teorema 2 (1,8288) difere do do Teorema A (0,9142) porque as redes diferem — ver §3.11.*

### Teorema 3 — Hodge–Morse / espectro do Hessiano (`theorem_B`)

| Artigo afirma | Reproduzido | Status |
|---|---|---|
| γ = 1,5; 6 nós, 9 arestas, β₁ = 4; autovalores γ−1 = 0,5 (×4) e γ+1 = 2,5 (×5); erro ~1e-9 | `eig_min` = 0,4999999999721911 (erro 2,8e-11); `n_eig_cycle`=4; `n_eig_cut`=5; β₁=4 | ✅ |
| γ = 0,5, losango (β₁ = 1): −0,5 e 1,5 (×3) | [−0,4999999999935709; 1,4999999995882485; 1,4999999999389193; 1,4999999999986375] (erro máx. 4,1e-10) | ✅ |
| Thevenin γ = 0,7; g_s·R = 0,19978; −0,3; 1,36697 (predito 1,36697); 1,7 (×2) | `gs_R` = 0,19978284769376606; [−0,2999999980634968; 1,3669683299399504; 1,7000000000457969; 1,7000000029030782] (erro máx. 2,9e-9) | ✅ ver §3.3 |

*Nota:* o script também verifica γ = 3,0 (`eig_min` = 1,9999999999467857, 4+5 modos), não listado na tabela do artigo.

### Teorema 4(a) — Pitchfork em γ = 1 (`pitchfork`)

| Artigo afirma | Reproduzido (`|g₁−g₂|/(g₁+g₂)`) | Status |
|---|---|---|
| Assimetria 1 (γ<1) / 0,01 (γ=1) / 0 (γ>1) | γ=0,5 → 1,000; γ=1,0 → 0,00990; γ=1,5 → 0,0 (na verdade ~1e-13) | ✅ |

### Teorema 4(c) — Dobra exata (`fold`)

| Artigo afirma | Reproduzido | Status |
|---|---|---|
| E_c = 1,7548 (γ=0,5, k=1, g_s=1) | `E_c` = 1,7547653506033232 (`g_c` = 0,3333) | ✅ |
| Para E < E_c, g = 0 é o único atrator | E = 1,5793: todos os `g0` ∈ {0,02; 0,2; 1,0; 3,0} → 0 | ✅ |
| Bacias de atração conforme previsto (biestabilidade) | E = 1,7723: `g0`={0,02; 0,2} → 0, `g0`={1,0; 3,0} → 0,4580; E = 2,0180: `g0`=0,02 → 0, demais → 1,0358 | ✅ |

### Teorema 4(d) — Transcrítica em cadeia (`chain_transcritical`)

| Artigo afirma | Reproduzido | Status |
|---|---|---|
| V_c = N·√c | c = 0,25: V_c = 0,5 / 1,0 / 1,5 / 2,0 para N = 1..4 | ✅ |
| Erro ≤ 1,2e-4 | 3,7e-13 (N=1); 1,9e-7 (N=2); 1,5e-5 (N=3); **1,176e-4** (N=4) | ✅ |

### Proposição 6 — Memória fracionária (`fractional`)

| Artigo afirma (após alinhamento) | Script atual (config. losango/Neumann) | Status |
|---|---|---|
| Inclinações log-log −0,915 / −0,712 / −0,495 (α = 0,9 / 0,7 / 0,5) | −0,9145 / −0,7123 / −0,4955 | ✅ |
| F não monótono para α = 0,5 com h = 0,2; monótono para h ≤ 0,1 | `F_monotone=False` (α=0,5, h=0,2, max ΔF = 3,7e-2); `max_dF ≤ −2,7e-7` para h = 0,1 | ✅ |

---

## 3. Análise das divergências e ressalvas

### 3.1 Teo. 1 — distância ao minimizador ≈ 1,7e-2

A integração termina em T = 60 (finito), então `max_dist_to_minimizer ≈ 0,0166` é a distância restante na janela observada, não uma falha de convergência: `max_dF_dt_positive = 0.0` (F nunca aumenta) e a distância decai monotonicamente. **A afirmação do artigo ("convergência ao minimizador") está correta; convém explicitar no artigo que a convergência é assintótica e o número reportado é o resíduo em T = 60.** A verificação numérica sustenta as hipóteses nos casos testados, mas não substitui a prova: a partir da revisão de 2026-11-28, o Teorema 1 é enunciado como **condicional** (convexidade de −J, coercividade e minimizador interior a provar por condição de contorno — ver §2.6 de `provas.md`).

### 3.2 Teo. 2 — "igualdade exata" vs. 5,4e-9

A identidade Σ g_e(Δφ_e)² = k·Σ g_e² é **exata analiticamente** (é a condição de estacionaridade ponto a ponto, grad F = 0, para γ = 2, c = 0). Numericamente o script avalia no minimizador aproximado do L-BFGS-B (`ftol=1e-15`, `gtol=1e-12`), o que dá desvio ≤ 5,4e-9. **Recomendação:** no artigo, trocar "Igualdade exata" por "Igualdade exata (analiticamente); numéricamente ≤ 6e-9, na tolerância do otimizador".

### 3.3 Teo. 3 — erro 2,9e-9 em um autovalor

O erro máximo observado é 2,9e-9 (autovalor 1,7 do caso Thevenin γ = 0,7), ligeiramente acima de "~1e-9". Os demais casos ficam em 2,8e-11 a 4,1e-10. **Recomendação:** escrever "erro ≤ 3e-9" ou "~1e-9" com nota de que o pior caso é 2,9e-9.

### 3.9 Prop. 6 — divergência identificada e corrigida (2026-11-28)

**Diagnóstico original:** o artigo descreve *"Testes numéricos (**losango, Neumann**, γ = 2, esquema L1)"*, mas o script `test_fractional` implementava **outra configuração** (rede de 5 nós / 7 arestas, modo Dirichlet, E = 1), que dava −0,555 / −0,464 / −0,297 — divergindo dos −0,921 / −0,720 / −0,487 do artigo.

**Correção aplicada (F0-1/F0-2a):** `test_fractional` foi alterado para a configuração descrita no artigo (losango: arestas (0,1),(0,2),(1,3),(2,3); Neumann, I = 1; γ = 2; Caputo-L1, N = 600, T = 120, janela 0,3T–0,95T). Resultados após o alinhamento:

| α | Artigo (números originais) | Script alinhado | Artigo (atualizado) |
|---|---|---|---|
| 0,9 | −0,921 | **−0,9145** | −0,915 ✅ |
| 0,7 | −0,720 | **−0,7123** | −0,712 ✅ |
| 0,5 | −0,487 | **−0,4955** | −0,495 ✅ |

Os números originais do artigo não são reproduzíveis exatamente por nenhuma janela/ajuste testado (varredura de 9 configurações; desvio mínimo observado ≤ 0,005), compatíveis com uma execução anterior com detalhes distintos. **Decisão:** atualizar os números do artigo para os efetivamente produzidos pelo script, tornando o texto 100% reproduzível.

**Verificações adicionais desta rodada:**

1. **Limitação do artigo confirmada e corrigida:** com α = 0,5 e h = 0,2, `F_monotone = False` — mas o aumento máximo (3,7e-2) ocorre no **2º passo** (o 1º passo *diminui* F em −0,33); a redação anterior ("o primeiro passo aumenta F em 8e-4") foi corrigida no artigo. A segunda parte da afirmação foi verificada: com h = 0,1 e h = 0,05, F é monótona (`max_dF ≤ −2,7e-7`) ✅.
2. `min_g` na configuração alinhada: 0,6299 (α=1) … 0,6373 (α=0,5) — a nota em `docs/analise-trabalho.md` (g_min > 0,008, da configuração antiga) foi atualizada.

### 3.10 Teo. 2 — correções P0 da revisão (2026-11-28)

O documento `OTRA_GAMMA_TRABALHO_REVISADO_TEOREMA_2.docx` corrige o Teorema 2: a identidade "dissipação = 2 × custo" não vale para toda a família OTRA-γ; ela é o **caso especial c = 0, γ = 2** da identidade estacionária geral D = γ·C_γ + (1−γ)·c·Σg. As correções P0 foram aplicadas e verificadas numericamente:

| P0 | Ação aplicada | Evidência (`codigo/results.json`) |
|----|---------------|-----------------------------------|
| 1. Enunciado geral + corolários | Teorema 2 reescrito no artigo e em `provas.md` (identidade geral, Cor. 2.1–2.3, fronteira/suporte ativo) | `theorem_2_general`: resíduo ≤ 5,1e-11 |
| 2. Teste "regra do meio" = caso c=0 γ=2 | `test_theorem_2` → `test_theorem_2_c0_g2` + `test_theorem_2_general` (falha deliberada de D=2C fora do caso) | `theorem_2`: abs_err ≤ 1,3e-8 (3 modos); `theorem_2_general`: \|D−2C\| = 0,12/0,73/0,67 |
| 3. Separar J_D, D_N, Thévenin | §2.2 do artigo e §3.1 de `provas.md` derivam cada envelope com sinal e domínio; verificação por diferenças finitas por modo | `theorem_2[modo].envelope_err` ≤ 4,2e-10 |
| 4. Índice de Morse restrito a −1<γ<1 | Teorema 3 (artigo) e §5 de `provas.md` com γ=1 degenerado e γ≤−1 fora do resultado | — (análise; espectros de Teo. 3 já reproduzidos, §3.3) |

**Casos da identidade geral (grafo losango 5 nós / 7 arestas):**

| Caso | Equilíbrio | resíduo \|D − (γC + (1−γ)cΣg)\| | \|D − 2C\| |
|---|---|---|---|
| Dirichlet, c=0, γ=3 | interior (min_g = 0,1545) | 2,4e-12 | 0,1231 |
| Dirichlet, c=0,1, γ=2 | interior (min_g = 0,1420) | 5,1e-11 | 0,7284 |
| Neumann, c=0,3, γ=2 | fronteira (5/7 ativas) | 1,1e-11 | 0,6660 |

O caso de fronteira confirma a ressalva §3.4 do documento: a identidade local vale apenas no suporte ativo E_+, mas a identidade somada permanece exata. O `results.json` agora acumula chaves (execuções parciais não apagam as demais), mantendo o arquivo coerente entre o script e os testes.

---

### 3.11 Teo. 2 — fator 2 aparente do P_diss (esclarecido 2026-12-10)

`P_diss` é a mesma quantidade, `Σ g·(Δφ)²`, nos dois testes; os valores diferem porque as redes diferem — Teorema A usa n=7, m=12 (grafo aleatório, semente 3) e Teorema 2 usa n=5, m=7 (arestas fixas). A razão próxima de 2 em Neumann (2,00046) é coincidência; em Dirichlet (0,125) e Thévenin (0,321) não há fator 2. Não é erro e não exige mudança no código nem no artigo. Confirmado por re-execução em 10/12/2026 (razão medida 2,0004587).

---

## 4. Pendências decorrentes

| ID | Pendência | Prioridade |
|----|-----------|-----------|
| F0-2a | ~~Decidir alinhamento da Prop. 6~~ | ✅ Concluído (script alinhado + artigo atualizado) |
| F0-2b | Ajustar redação do artigo: resíduo em T=60 (Teo. 1), tolerância numérica (Teo. 2), "erro ≤ 3e-9" (Teo. 3) | Alta |
| F0-4 | Teste dedicado do Teorema 2 (adicionado nesta rodada: `tests/test_theorem_2.py`) | ✅ Concluído |
| F0-5 | Aplicar correções P0 do documento de revisão do Teorema 2 (enunciado geral + corolários, caso c=0 γ=2, separação J_D/D_N/Thévenin, índice de Morse −1<γ<1) | ✅ Concluído (ver §3.10) |

---

*Gerado manualmente a partir de `codigo/results.json` (execução de 2026-11-28).*
