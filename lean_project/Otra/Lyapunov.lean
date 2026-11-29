/-
Componente de Lyapunov do Teorema 1 — formalização parcial com Mathlib
(primeiro passo do F1-2 "melhor esforço").

O artigo (artigo-completo.md, §3 e §4) formaliza aqui o item (2) do
Teorema 1, que é a Proposição 1 do rascunho:

    A dinâmica OTRA-γ é um fluxo de gradiente de F com métrica diag(1/g_e):
        ġ_e = −(g_e/τ) · ∂F/∂g_e,
    donde, ao longo de qualquer trajetória,
        dF/dt = Σ_e (∂F/∂g_e) · ġ_e = −(1/τ) · Σ_e g_e · (∂F/∂g_e)²  ≤ 0
    (para g_e ≥ 0), com igualdade só em pontos estacionários.

Este módulo prova exatamente essa identidade e as desigualdades associadas.
É o núcleo analítico do argumento de Lyapunov; os demais itens do Teorema 1 —
coercividade, existência/unicidade do minimizador, interioridade e o
princípio de invariância de LaSalle (itens 1, 3 e 4) — permanecem
pendentes de formalização (ver papers/02-provas-formais/provas.md §2.6).

O módulo `Otra.lean` (Teorema 2) continua independente de Mathlib; este
arquivo é o primeiro a exigir a dependência declarada no `lakefile.toml`.
-/
import Mathlib

/-- Velocidade de adaptação (lei de adaptação como fluxo de gradiente):
    ġ_e = −(g_e · ∂_e F)/τ. -/
noncomputable def adaptVelocity {ι : Type*} (τ : ℝ) (g dF : ι → ℝ) (e : ι) : ℝ := -(g e * dF e) / τ

/-- **Proposição 1 / item (2) do Teorema 1 — identidade de Lyapunov.**
Para τ > 0, ao longo do fluxo de gradiente ġ_e = −(g_e·∂_e F)/τ,

    Σ_e ∂_e F · ġ_e = −(1/τ) · Σ_e g_e · (∂_e F)².

Não usa nenhuma hipótese sobre F além da forma do campo vetorial: é
identidade algébrica sobre ℝ (soma finita, indexada por qualquer tipo
finito ι de arestas). -/
theorem lyapunov_derivative_identity
    {ι : Type*} [Fintype ι] (τ : ℝ) (hτ : 0 < τ) (g dF : ι → ℝ) :
    ∑ e, dF e * adaptVelocity τ g dF e = -(1 / τ) * ∑ e, g e * dF e ^ 2 := by
  have h : ∀ e, dF e * adaptVelocity τ g dF e = -(1 / τ) * (g e * dF e ^ 2) := by
    intro e
    unfold adaptVelocity
    simp only [div_eq_mul_inv]
    ring
  simp only [h]
  exact (Finset.mul_sum _ _ _).symm

/-- **Monotonia não crescente de F (item (2) do Teorema 1).**
Se todas as condutâncias são não negativas (g_e ≥ 0), então dF/dt ≤ 0:
F é de Lyapunov para o fluxo OTRA-γ. -/
theorem lyapunov_derivative_nonpos
    {ι : Type*} [Fintype ι] (τ : ℝ) (hτ : 0 < τ) (g dF : ι → ℝ)
    (hg : ∀ e, 0 ≤ g e) :
    ∑ e, dF e * adaptVelocity τ g dF e ≤ 0 := by
  rw [lyapunov_derivative_identity τ hτ g dF]
  have hsum : 0 ≤ ∑ e, g e * dF e ^ 2 :=
    Finset.sum_nonneg fun e _ => mul_nonneg (hg e) (sq_nonneg _)
  have hinv : 0 < 1 / τ := one_div_pos.mpr hτ
  nlinarith

/-- **Decaimento estrito fora dos estacionários.** Se alguma aresta tem
g_e > 0 e ∂_e F ≠ 0, então dF/dt < 0. -/
theorem lyapunov_derivative_strict
    {ι : Type*} [Fintype ι] (τ : ℝ) (hτ : 0 < τ) (g dF : ι → ℝ)
    (hg : ∀ e, 0 ≤ g e) (e0 : ι) (hg0 : 0 < g e0) (hdF : dF e0 ≠ 0) :
    ∑ e, dF e * adaptVelocity τ g dF e < 0 := by
  rw [lyapunov_derivative_identity τ hτ g dF]
  have hterm : 0 < g e0 * dF e0 ^ 2 := mul_pos hg0 (sq_pos_iff.mpr hdF)
  have hle : g e0 * dF e0 ^ 2 ≤ ∑ e, g e * dF e ^ 2 :=
    Finset.single_le_sum (fun e _ => mul_nonneg (hg e) (sq_nonneg _)) (Finset.mem_univ e0)
  have hinv : 0 < 1 / τ := one_div_pos.mpr hτ
  nlinarith
