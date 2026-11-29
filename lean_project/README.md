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

### 2. Teorema 1 (parcial) — Mathlib (`Otra/Lyapunov.lean`)

Com a dependência Mathlib `v4.36.0-rc2` habilitada no `lakefile.toml` (mesma tag do
`lean-toolcache`), o módulo `Otra/Lyapunov.lean` formaliza o **item (2) do Teorema 1**
(Proposição 1 — argumento de Lyapunov), sem `sorry`:

| Resultado | Enunciado formalizado | Nome |
|---|---|---|
| Identidade de Lyapunov | `Σ ∂_e F · ġ_e = −(1/τ) · Σ g_e · (∂_e F)²` para `ġ_e = −(g_e·∂_e F)/τ` | `lyapunov_derivative_identity` |
| Monotonia de F | `g_e ≥ 0 ⟹ dF/dt ≤ 0` | `lyapunov_derivative_nonpos` |
| Decaimento estrito | `g_{e0} > 0 ∧ ∂_{e0}F ≠ 0 ⟹ dF/dt < 0` | `lyapunov_derivative_strict` |

**Pendente do Teorema 1:** itens 1, 3 e 4 — invariantância do ortante, coercividade,
existência/unicidade do minimizador interior e convergência via LaSalle (ver
`papers/02-provas-formais/provas.md` §2.6).

A raiz `OtraMathlib.lean` re-exporta os dois módulos; o `lake build` padrão compila
as duas bibliotecas, e a CI audita os axiomas de ambas as raízes (`Otra` e
`Otra.Lyapunov`).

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
  existe no repositório `mathlib4`). Ele sustenta o módulo `Otra/Lyapunov.lean` e os
  próximos passos do Teorema 1: convexidade de `F`, coercividade e o argumento de
  LaSalle (`Analysis.Convex`, `Topology`, etc.).
- O Teorema 1 é, na revisão atual, **condicional** (convexidade de `−J`, coercividade
  e minimizador interior a demonstrar por condição de contorno — ver
  `papers/02-provas-formais/provas.md` §2.6).

## Notas sobre a versão anterior

- O `lakefile.toml` antigo declarava `Mathlib` como `[[lean_lib]]` local (incorreto:
  Mathlib deve ser `require`). Isso foi corrigido; o projeto agora é autocontido.
- Os esqueletos antigos (`_entry.lean`, `Math.lean`, `Math/Basic.lean`) foram movidos
  para `_arquivo/`.
