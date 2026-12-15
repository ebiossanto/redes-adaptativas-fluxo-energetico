# Teoria em aberto — Desenvolvimento e Continuidade

**Data:** 2026-12-14 · **Status:** trabalho em curso (itens F2-1 … F2-4 do `docs/roadmap-desenvolvimento.md`)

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

### 1.2 Desenvolvimento novo: extensão a c > 0

Com custo linear c > 0 a lei de aresta deixa de ser potência pura. Para e ativo,
com corrente i_e:

```
|Δφ_e|² = c + k_e·g_e^{γ−1},  |i_e| = g_e·|Δφ_e|
⇒  |Δφ_e|^{1+γ} = c·|Δφ_e|^{1−γ}·|Δφ_e|^{2γ}... 
```

eliminando g_e = |i_e|/|Δφ_e|:

```
|Δφ_e|² = c + k_e·(|i_e|/|Δφ_e|)^{γ−1}
⇒ |Δφ_e|^{1+γ} = c·|Δφ_e|^{γ}·... 
```

forma canônica (multiplicando por |Δφ_e|^{1−γ}):

```
|Δφ_e|² − c = k_e·|i_e|^{γ−1}·|Δφ_e|^{γ−1}
⇒  (|Δφ_e|² − c)·|Δφ_e|^{1−γ} = k_e·|i_e|^{γ−1}        (★)
```

(★) é uma equação implícita monótona em |Δφ_e| > √c: define
`Φ_e(i) := |Δφ_e|` como função **decrescente** de |i| (resistência diferencial
negativa preservada), com `Φ_e(i) ~ k_e^{1/(1+γ)}·i^{−b}` quando c → 0 e
`Φ_e(i) ≥ √c` sempre. A estrutura do §3.1 de F2-1 sobrevive:

- **Proposta de limite inferior:** para qualquer equilíbrio não nulo com corrente de
  fonte I > 0, a mesma decomposição em caminho (G acíclico orientado pelo potencial,
  `i_e ≤ I` em aresta do caminho P) dá

  ```
  E = I/g_s + Σ_{e∈P} Φ_e(I) ≥ I/g_s + Σ_{e∈P} Φ_e(I) ≥ min_{I>0}[ I/g_s + K̃_P(I) ]
  ```

  com `K̃_P(I) = Σ_{e∈P} Φ_e(I)` — o problema continua sendo **1-D em I**, mas com
  Φ_e implícita (resolver (★) por Newton/bissecção; monotone → convergência garantida).
- **Proposta de exatidão:** caminho P em série → E(I) = I/g_s + Σ Φ_e(I) com
  Φ_e decrescente → E(I) → ∞ em I → 0⁺ (pois Φ_e → ∞) e em I → ∞ (pois I/g_s → ∞,
  Φ_e ≥ √c); logo existe mínimo e, para E ≥ E_c(P), dois ramos I₋ ≤ I* ≤ I₊ —
  a **dobra persiste**. Definição: `E_c(G) = min_P min_I E_P(I)` (mínimo sobre
  caminhos simples s–t, finitos → bem definido).
- **Estabilidade:** o Hessiano de F em suporte de caminho tem mesma estrutura
  `diag(d_e) − (2I²/D)·vvᵀ` com `d_e = ∂²/∂g_e²[k_e g_e^γ/γ] − ∂²J/∂g_e²`, e o
  critério `I > I*(K_P)` é substituído pela condição implícita obtida de
  `1 > (2I²/D)·Σ v_e²/d_e` com v_e = 1/g_e² (avaliar numericamente; ver
  `hessF_numeric` em `codigo/otra_unified.py`).

**Status:** enunciado + estratégia; prova fechada pendente de escrita completa e revisão.

### 1.3 Aberto

1. Prova completa de 1.2 (limite inferior + exatidão + estabilidade com c > 0).
2. γ_e distintos por aresta e c_e heterogêneos.
3. Modo Neumann (corrente imposta) e γ ≥ 1.
4. Bacias de atração (o teorema localiza equilíbrios, não bacias).
5. Validação humana da prova F2-1 base (c = 0).

---

## 2. Fluxo fracionário de Caputo (F2-2)

### 2.1 Estado

- **Proposição 6** (artigo): relaxação `‖g − g*‖ ~ t^(−α)` por Mittag-Leffler,
  verificada numericamente (losango, Neumann, γ = 2, esquema L1;
  `python codigo/otra_unified.py frac`, `tests/test_fractional.py`).
- **Não provado:** monotonia contínua de F(t) no fluxo fracionário (limitação
  documentada no §4 do artigo: artefato de discretização L1 para h grande).

### 2.2 Desenvolvimento novo: monotonia local de F para γ ≥ 1

Seja F C² estritamente convexa perto de um mínimo interior não degenerado g*, com
Hessiano H ≻ 0, e o fluxo fracionário linearizado com mobilidade M = diag(g*):

```
τ^α · D_t^α ε = −M·H·ε,   ε = g − g*.
```

Seja S = M^{1/2}·H·M^{1/2} ≻ 0 (autovalores λ_i > 0, reais) e ε̃ = M^{1/2}ε.
Então `D^α ε̃ = −(1/τ^α)·S·ε̃`, diagonalizável por ortogonal Q:

```
ε̃(t) = Σ_i c_i·E_α(−λ_i·t^α/τ^α)·q_i,
F(g(t)) − F(g*) = ½ εᵀHε = ½ ε̃ᵀ S ε̃... (aproximação quadrática)
              = ½ Σ_i c_i²·λ_i·E_α(−λ_i t^α/τ^α)²  (modos ortogonais)
```

como `x ↦ E_α(−λ x^α)` é **decrescente** em [0,∞) (derivada de Mittag-Leffler
negativa para α ∈ (0,1]), cada termo é não crescente:

**Proposição (local, a provar formalmente).** Para o fluxo fracionário linearizado em
um mínimo não degenerado de F com γ ≥ 1, F(g(t)) é não crescente em t e
`F(t) − F* ~ t^(−2α)` (pois E_α(−ct^α) ~ t^(−α)/Γ(1−α)).

Isso explica e formaliza a observação numérica da Fig. 5 (curvas "não crescentes")
e complementa a Proposição 6 (que trata ‖ε‖, não F).

**Verificação numérica (2026-12-14):** série de Mittag-Leffler direta,
α ∈ {0,3; 0,5; 0,7; 0,9} × λ ∈ {0,1; 1; 5}, t ∈ [0,05; 30]: incremento máximo de
`E_α(−λt^α)` = **−1,8e−05 < 0** → decrescente em toda a grade. Como E_α > 0,
`E_α²` é decrescente e `F−F* = ½Σcᵢ²λᵢE_α²` é soma de termos decrescentes →
**F não crescente** (linearização). (Clássico: E_α(−x) é completamente monotona
para α ∈ (0,1] — Pollard 1948.)

**Positividade (g > 0):** no caso inteiro usa-se fator integrante; para Caputo não há
regra da cadeia. Caminho proposto: para γ ≥ 1 a dinâmica em u = log g,
`τ^α D^α u = Δφ² − c − k·e^{(γ−1)u}`, tem segundo membro limitado inferiormente
(Δφ² ≥ 0, c, k fixos) → por comparação escalar com `D^α u ≥ −C` (solução
`u(t) ≥ u(0) − C t^α/Γ(1+α)`), u explodir para −∞ exige tempo infinito → g > 0
preservado em tempo finito. **A provar.**

### 2.3 Aberto

1. Prova da Proposição 2.2 (inclui regularidade de E_α e aproximação de Taylor com
   controle do resto no domínio invariante).
2. Monotonia **global** de F (não apenas local/linearizada) para α ∈ (0,1).
3. Positividade com γ < 1 (x = g^{1−γ} e extinção em tempo finito vs. fracionário).
4. Estabilidade do esquema L1 (referência: Tang–Yu–Zhou 2019 já citada no artigo).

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

### 3.2 Resultado novo: estabilidade incondicional para m = 2

**Proposição.** Se m = 2 (duas arestas), todo equilíbrio interior com H ≻ 0 é
assintoticamente estável para **todo** Ω ∈ ℝ: não há bifurcação de Hopf em duas arestas.

*Conta:* com A = [[0,−1],[1,0]] e M = D + ΩA:

```
tr(M·H) = tr(D·H) + Ω·tr(A·H) = tr(D·H)        (tr(A·S) = 0 p/ S simétrica ✓)
det(M·H) = det(M)·det(H) = (d₁d₂ + Ω²)·det(H) > 0
```

raízes de λ² − tr(MH)·λ + det(MH) = 0 têm soma `tr(DH) > 0` (pois D, H ≻ 0)
e produto > 0 → Re λ > 0 para MH → Re λ < 0 para −MH (o sistema). ∎

**Verificação numérica (2026-12-14):** 300 sorteios de (H ≻ 0, D ≻ 0) × 26 valores
de Ω ∈ [0,50] → `max Re(λ) = −0,057 < 0`; identidades de tr e det confirmadas
(exato em precisão de máquina). *Obs.: a primeira versão desta nota usou
`(I − ΩJ)·D·H` e foi **refutada pela mesma checagem* (`tr(J·D·H) ≠ 0` porque D·H
não é simétrica) — corrigida para `(D + ΩA)·H`.*

**Consequência:** em duas arestas o acoplamento Casimir só **desloca os autovalores
para o plano complexo** (oscilação amortecida, frequência crescente com Ω), sem
perder estabilidade — exatamente a "aparência de oscilação" da Prop. 5.3.

### 3.3 Caso geral (m ≥ 3) e critério de Hopf

- **Conjectura (Hopf para m ≥ 3):** com `tr = tr(DH) > 0` fixa, um par complexo
  pode cruzar o eixo imaginário quando outro autovalor é muito negativo
  (troca de assinatura de Krein). Critério: existe ω > 0 com
  `det(iω·I + (D + ΩA)·H) = 0` — resolver Re/Im = 0 em (ω, Ω);
  Ω_c = primeiro zero do determinante em Ω > 0.
- **Estabilidade conforme Matignon** (já citada no artigo): para
  `D_t^α x = A·x`, o sistema é estável sse `|arg λ_i(A)| > α·π/2` para todo i.
  Com α < 1 o setor instável **alarga-se** (autovalores com |arg λ| < απ/2), logo a
  ordem fracionária **facilita** a instabilidade ao redor do eixo imaginário —
  o limiar Ω_c(α) ≤ Ω_c(1). A provar/computar.

### 3.4 Verificação numérica prevista

- Autovalores de `−(D + ΩA)·H` numéricos (`numpy.linalg.eigvals`) para losango
  (m = 4) e dois canais (m = 2) varrendo Ω ∈ [0, 50]: m = 2 → Re λ < 0 sempre
  (confirma 3.2); m = 4 → procurar cruzamento (confirma/refuta 3.3).
- Novo teste sugerido: `tests/test_casimir_hopf.py` (chave `hopf` em `otra_unified.py`).

### 3.5 Aberto

1. Prova formal de 3.2 (escrita) e de 3.3 (existência de Ω_c para m ≥ 3).
2. Ω_c(α) no caso fracionário (Matignon + autovalores de A).
3. Simulação não linear perto de Ω_c (ciclo limite? atrator estranho?).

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

- **Positividade:** trivialmente preservada (g = e^u > 0); a extinção em tempo
  finito de γ < 1 **desaparece** com σ > 0 — a aresta é refugida pelo ruído
  (seleção estocástica de ramos).
- **Distribuição estacionária (m = 1 ou potencial separável):** drift
  `b(u) = −∂_u[ β⁻¹·U(u) ]` com `β = 2/(τσ²)` e
  `U(u) = F(e^u) + (τσ²/2)·u`, dá densidade de Gibbs

  ```
  π(u) ∝ exp(−β·U(u))  ⇔  π(g) ∝ g^{−1}·exp(−2·F(g)/(τ·σ²))    (g > 0)
  ```

  **Interpretação:** o ruído multiplicativo implementa o ensemble canônico do
  funcional F com "temperatura" `T_eff = τσ²/2`, com fator entópico `g^{−1}`
  (Jacobiano de log). Para γ > 1 e F coerciva, π é normalizável quando
  `∫₀ g^{−1}e^{−βF}dg < ∞` — caso contrário (F(0) finito e γ ≥ 1) a massa escorre
  para g → 0 (**seleção por extinção**), coerente com o poda algebricamente
  lenta do artigo.
- **Seleção de ramos (γ < 1, região de dobra):** com dois mínimos locais de F
  (ramo interior g₊ e estado podado), a razão de ocupação segue Kramers:

  ```
  π(g₊)/π(g₀) ~ exp(−β·ΔF),   ΔF = F(sela) − F(mínimo)
  ```

  → **conjectura verificável:** varrer σ e medir a fração de tempo no ramo interior;
  log da razão deve ser linear em 1/σ² com inclinação −2ΔF/τ.

### 4.3 Aberto

1. Caso m ≥ 2 com acoplamento via Laplaciano (não separável): existência/unicidade
   de π (teoria de processos de Markov com difusão degenerada — Feller).
2. Regime de ruído forte: seleção estocástica vs. determinística na dobra (rampa de E).
3. Ruído aditivo em u com correlação (Onsager–Casimir estocástico) e produção de
   entropia (ligação com Prop. 5.1).
4. Teste numérico: `tests/test_stochastic_branch.py` (Euler–Maruyama em u,
  histograma vs. π, razão de Kramers).

---

## 5. Continuidade — plano e rotina

### 5.1 Prioridades (próximas entregas)

| # | Item | Entrega | Esforço |
|---|------|---------|---------|
| 1 | F2-3 m = 2 (Prop. 3.2) | prova escrita + `test_casimir_hopf.py` | pequeno |
| 2 | F2-2 monotonia local (Prop. 2.2) | prova + extensão de `test_fractional.py` | médio |
| 3 | F2-1 c > 0 (§1.2) | prova completa + `fold` com c > 0 no script | médio |
| 4 | F2-4 Gibbs/Kramers (§4.2) | simulação Euler–Maruyama + teste | médio |
| 5 | F2-3 m ≥ 3 (Hopf numérico) | varredura Ω + teste | pequeno |

### 5.2 Rotina de verificação

```powershell
Set-Location "D:\Redes adaptativas\repositorio-github\redes-adaptativas-fluxo-energetico"
python -m pytest tests/ -q            # 14 passed (baseline)
python codigo/otra_unified.py frac    # Prop. 6 / F2-2
python codigo/otra_unified.py foldG foldH   # F2-1
```

CI (GitHub Actions): 4 jobs — Lean (`axiom-audit` ×4 raízes), pytest, Verilog, FPGA —
devem permanecer verdes a cada push; novo teste entra no job "Suite pytest" sem
alteração de workflow.

### 5.3 Critérios de encerramento por item

- **F2-1:** prova de 1.2 revisada item a item (mesmo padrão da revisão de 12/12/2026)
  + teste numérico com c > 0 reproduzindo E_c(G) em ≥ 3 grafos.
- **F2-2:** proposição 2.2 com resto de Taylor controlado + teste de monotonia de F
  com h pequeno (já observado: max ΔF ≤ −2,7e-7 para h ≤ 0,1).
- **F2-3:** Prop. 3.2 escrita; Ω_c computado para m ≥ 3 com teste automatizado.
- **F2-4:** π(g) confirmada por histograma (KS ou χ²) e regressão de Kramers
  com R² > 0,99.

### 5.4 Riscos

- F2-2 global: sem regra da cadeia para Caputo, a monotonia global pode exigir
  hipóteses fortes (F convexa + coerciva já garantem o caso linearizado; o não
  linear é o risco).
- F2-3 m ≥ 3: pode não existir Ω_c (estabilidade incondicional) — o teste numérico
  decide antes da prova.
- F2-4: difusão degenerada (σ·g) pode dificultar existência de π — restringir a
  regime de suporte compacto ou σ constante em u.

---

*Documento vivo: atualizar a coluna Status de cada seção a cada fechamento e refletir
em `docs/roadmap-desenvolvimento.md` (F2-1…F2-4) e no `CONTINUITY.md`.*
