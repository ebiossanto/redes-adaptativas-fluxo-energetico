# OTRA-γ — formalização em Lean 4

Prova de conceito em Lean 4 do modelo **OTRA-γ** (*Redes Adaptativas por Fluxo de
Energia*), formalizando o **Teorema 2 corrigido** (revisão matemática de 2026-11-28):
a identidade estacionária entre dissipação de Joule e custo.

## O que está formalizado (núcleo puro, sem Mathlib)

O arquivo `Otra.lean` prova, sem `sorry`, três resultados (γ = 2, custo linear `c` e
penalização quadrática `k`), usando apenas o núcleo do Lean 4 (ℚ e listas finitas):

| Teorema | Enunciado formalizado | Nome em `Otra.lean` |
|---|---|---|
| Identidade estacionária (γ = 2) | `D = Σ(c·g + k·g²)` sob `(Δφ_e)² = c + k·g_e` | `stationary_identity_gamma2` |
| Regra do meio (Cor. 2.2, c = 0) | `D = k·Σ g²` (= 2M com M := (k/2)·Σg²) | `middle_rule` |
| Lema auxiliar | `Σ(k·x) = k·Σx` | `sum_mul_left` |

Além disso, duas **instâncias concretas** (provas fechadas via `native_decide` / uso
direto do teorema) verificam os resultados numa rede de 3 arestas.

## Como compilar e executar

```bash
lake update   # resolve a toolchain (sem dependências externas)
lake build    # verifica todos os teoremas
lake exe otra # imprime uma verificação numérica concreta
```

## Escopo e próximos passos

- A identidade do Teorema 2 é **puramente algébrica** e não exige Mathlib; por isso
  optamos por formalizá-la no núcleo do Lean 4 (build em segundos).
- O **Teorema 1** (convexidade de `F` e convergência ao minimizador) exige `Mathlib`
  (`Analysis.Convex`, topologia, etc.). Para habilitá-lo, adicione ao `lakefile.toml`:

  ```toml
  require mathlib from git "https://github.com/leanprover-community/mathlib4.git" @ "v4.36.0-rc2"
  ```

  e rode `lake update` + `lake build` (o build frio do Mathlib é demorado). O Teorema 1
  é, na revisão atual, **condicional** (convexidade de `−J`, coercividade e minimizador
  interior a demonstrar por condição de contorno — ver `papers/02-provas-formais/provas.md` §2.6).

## Notas sobre a versão anterior

- O `lakefile.toml` antigo declarava `Mathlib` como `[[lean_lib]]` local (incorreto:
  Mathlib deve ser `require`). Isso foi corrigido; o projeto agora é autocontido.
- Os esqueletos antigos (`_entry.lean`, `Math.lean`, `Math/Basic.lean`) foram movidos
  para `_arquivo/`.
