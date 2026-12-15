# OTRA-γ — formalização em Lean 4

Prova de conceito em Lean 4 do modelo **OTRA-γ** (*Redes Adaptativas por Fluxo de
Energia*), formalizando o **Teorema 2 corrigido** (revisão matemática de 2026-11-28):
a identidade estacionária entre dissipação de Joule e custo.

## O que está formalizado

### 1. Teorema 2 — núcleo puro, sem Mathlib (`Otra.lean`)

O arquivo `Otra.lean` prova, sem `sorry`, três resultados (γ = 2, custo linear `c` e
penalização quadrática `k`), usando apenas o núcleo do Lean 4 (ℚ e listas finitas):

| Teorema | Enunciado formalizado | Nome em `Otra.lean` |
|---|---|---|
| Identidade estacionária (γ = 2) | `D = Σ(c·g + k·g²)` sob `(Δφ_e)² = c + k·g_e` | `stationary_identity_gamma2` |
| Regra do meio (Cor. 2.2, c = 0) | `D = k·Σ g²` (= 2M com M := (k/2)·Σg²) | `middle_rule` |
| Lema auxiliar | `Σ(k·x) = k·Σx` | `sum_mul_left` |

Além disso, duas **instâncias concretas** (provas fechadas via `native_decide` / uso
direto do teorema) verificam os resultados numa rede de 3 arestas.

### 2. Teorema 1 (itens 1–3) — Mathlib (`Otra/Lyapunov.lean`, `Otra/Theorem1.lean`)

Com a dependência Mathlib `v4.36.0-rc2` habilitada no `lakefile.toml` (mesma tag do
`lean-toolcache`), os módulos abaixo formalizam os itens (1), (2) e (3) do Teorema 1,
sem `sorry`:

**Item (2) — `Otra/Lyapunov.lean` (Proposição 1 — argumento de Lyapunov):**

| Resultado | Enunciado formalizado | Nome |
|---|---|---|
| Identidade de Lyapunov | `Σ ∂_e F · ġ_e = −(1/τ) · Σ g_e · (∂_e F)²` para `ġ_e = −(g_e·∂_e F)/τ` | `lyapunov_derivative_identity` |
| Monotonia de F | `g_e ≥ 0 ⟹ dF/dt ≤ 0` | `lyapunov_derivative_nonpos` |
| Decaimento estrito | `g_{e0} > 0 ∧ ∂_{e0}F ≠ 0 ⟹ dF/dt < 0` | `lyapunov_derivative_strict` |

**Itens (1) e (3) — `Otra/Theorem1.lean`:**

| Resultado | Enunciado formalizado | Nome |
|---|---|---|
| Invariância do ortante (item 1) | `ġ_e = g_e·h_e(g)` com `h` contínua ∧ `g 0 e > 0 ⟹ g t e > 0` (fator integrante + FTC) | `pos_solution_scalar_ode`, `orthant_invariant` |
| Potência estritamente convexa | `(k/γ)·x^γ` estritamente convexa em `[0,∞)` para `γ > 1`, `k > 0` | `strictConvexOn_powerTerm` |
| Soma separável estrita | `Σ_e g_e^γ` estritamente convexa no ortante para `γ > 1` | `strictConvexOn_sum_rpow`, `strictConvexOn_pos_smul` |
| F estritamente convexa (item 3) | `ConcaveOn ℝ (Ici 0) J ⟹ F = −J + c·Σ g_e + (k/γ)·Σ g_e^γ` estritamente convexa | `strictConvexOn_F` |
| Coercividade e subníveis (item 4) | `Coercive F` ⟹ subníveis limitados e pré-compactos (Heine–Borel) | `Coercive`, `isBounded_sublevel_of_coercive`, `isCompact_sublevel_of_coercive` |
| Minimizador (item 4) | existência (semicont. inferior + compacidade) e unicidade (convexidade estrita) | `exists_isMinOn_of_compact`, `unique_minOn_of_strictConvexOn` |
| Condição de 1ª ordem (item 4) | `F` convexa: `F y ≥ F x + ∇F x·(y − x)` | `firstOrder_convexOn` |
| Convergência (item 4) | dissipação uniforme + monotonia + limitação ⟹ `F(u t) → m = F g*` | `tendsto_atTop_of_dissipation` |

A raiz `OtraMathlib.lean` re-exporta os quatro módulos; o `lake build` padrão compila
as duas bibliotecas, e a CI audita os axiomas das quatro raízes (`Otra`,
`Otra.Lyapunov`, `Otra.Theorem1` e `Otra.Convergence`).

## Como compilar e executar

```bash
lake exe cache get  # baixa o cache binário do Mathlib (~5 GB, uma vez; opcional localmente)
lake build          # verifica todos os teoremas das duas bibliotecas
lake exe otra       # imprime uma verificação numérica concreta (Teorema 2)
```

## Escopo e próximos passos

- A identidade do Teorema 2 é **puramente algébrica** e não exige Mathlib; por isso
  optamos por formalizá-la no núcleo do Lean 4 (`Otra.lean` permanece copiável para
  qualquer projeto Lean 4 cru, sem a dependência Mathlib).
- O Mathlib está **habilitado** (tag `v4.36.0-rc2`, igual ao `lean-toolchain`; a tag
  existe no repositório `mathlib4`). Ele sustenta os módulos `Otra/Lyapunov.lean`,
  `Otra/Theorem1.lean` e `Otra/Convergence.lean` — os quatro itens do Teorema 1
  estão formalizados, sem `sorry`.
- O Teorema 1 é, na revisão atual, **condicional** (convexidade de `−J`, coercividade
  e minimizador interior a demonstrar por condição de contorno — ver
  `papers/02-provas-formais/provas.md` §2.6).

## Notas sobre a versão anterior

- O `lakefile.toml` antigo declarava `Mathlib` como `[[lean_lib]]` local (incorreto:
  Mathlib deve ser `require`). Isso foi corrigido; o projeto agora é autocontido.
- Os esqueletos antigos (`_entry.lean`, `Math.lean`, `Math/Basic.lean`) foram movidos
  para `_arquivo/`.
