/-
Itens (1) e (3) do Teorema 1 — continuação da formalização com Mathlib
(F1-2), após `Otra/Lyapunov.lean`, que fecha o item (2).

Item (1) — invariância do ortante positivo (§2.1 de
`papers/02-provas-formais/provas.md`):

    dg_e/dt = g_e · h_e(g),  h_e contínuo  ⇒  g_e(t) = g_e(0) · exp(∫₀ᵗ h_e) > 0

Formaliza-se o lema escalar (f' = f·H com H contínua preserva o sinal;
prova via fator integrante e teorema fundamental do cálculo) e a leitura
vetorial para o campo OTRA, assumindo — como o artigo — a existência de
solução global.

Item (3) — convexidade estrita de F (§2.3): com a hipótese EXPLICITA de
concavidade de J (condição de contorno, §2.6), o funcional

    F(g) = −J(g) + c·Σ_e g_e + (k/γ)·Σ_e g_e^γ

é estritamente convexo no ortante para γ > 1 e k > 0 (para qualquer c;
em particular c ≥ 0 do modelo) — donde unicidade do minimizador (no
máximo um ponto crítico global). A coercividade e a convergência (item
4) estão em `Otra/Convergence.lean`, sob hipóteses explícitas.

Sem `sorry`; auditoria de axiomas na CI (raiz `Otra.Theorem1`).
-/
import Mathlib

open intervalIntegral

/-! ### Item (1): invariância do ortante positivo -/

/-- **Item (1), lema escalar — preservação de sinal.**
Se `f : ℝ → ℝ` satisfaz `f' = f · H` com `H` contínua e `f 0 > 0`, então
`f t > 0` para todo `t`. (A diferenciabilidade de `f` decorre de `hode`.)

É a formalização da identidade do §2.1, `f(t) = f(0)·exp(∫₀ᵗ H)`:
define-se `u := f · exp(−∫₀ᵗ H)`, mostra-se `u' = 0` (produto + cadeia +
FTC) e conclui-se `f(t) = f(0)·exp(∫₀ᵗ H) > 0`. -/
theorem pos_solution_scalar_ode
    (H f : ℝ → ℝ) (hH : Continuous H)
    (hode : ∀ t, HasDerivAt f (f t * H t) t)
    (hf0 : 0 < f 0) : ∀ t, 0 < f t := by
  intro t
  -- Primitiva Φ(t) = ∫₀ᵗ H (FTC para H contínua)
  set Φ : ℝ → ℝ := fun u => ∫ x in 0..u, H x with hΦdef
  have hΦ : ∀ s, HasStrictDerivAt Φ (H s) s := fun s => by
    rw [hΦdef]
    exact integral_hasStrictDerivAt_right (hH.intervalIntegrable 0 s)
      (hH.stronglyMeasurableAtFilter MeasureTheory.volume (nhds s)) hH.continuousAt
  -- u = f · exp(−Φ) tem derivada nula em todo ponto
  have hderiv : ∀ s, HasDerivAt (fun x => f x * Real.exp (-Φ x))
      (f s * H s * Real.exp (-Φ s) + f s * (Real.exp (-Φ s) * (-H s))) s := fun s =>
    (hode s).mul (((hΦ s).hasDerivAt.neg).exp)
  have hzero : ∀ s, deriv (fun x => f x * Real.exp (-Φ x)) s = 0 := fun s => by
    rw [(hderiv s).deriv]
    ring
  have hdiff : Differentiable ℝ fun x => f x * Real.exp (-Φ x) :=
    fun s => (hderiv s).differentiableAt
  -- u é constante: u 0 = u t
  have hkey : f 0 * Real.exp (-Φ 0) = f t * Real.exp (-Φ t) :=
    is_const_of_deriv_eq_zero hdiff hzero 0 t
  have hΦ0 : Φ 0 = 0 := by
    rw [hΦdef]
    exact integral_same
  simp [hΦ0, Real.exp_zero] at hkey
  -- exp(−Φ t) · exp(Φ t) = 1
  have hexp : Real.exp (-Φ t) * Real.exp (Φ t) = 1 := by
    rw [← Real.exp_add, neg_add_cancel, Real.exp_zero]
  -- daí f t = f 0 · exp(Φ t) > 0
  have hft : f t = f 0 * Real.exp (Φ t) := by
    have h := congrArg (fun z => z * Real.exp (Φ t)) hkey
    rw [mul_assoc, hexp, mul_one] at h
    exact h.symm
  rw [hft]
  exact mul_pos hf0 (Real.exp_pos _)

/-- **Item (1), lema vetorial — ortante positivo invariante.**
Seja `g : ℝ → ι → ℝ` uma solução diferenciável do campo de adaptação
`ġ_e = g_e · h_e(g)`, com `h` contínuo em cada coordenada. Se `g 0 e > 0`
para toda aresta `e`, então `g t e > 0` para todo `t` e toda `e`.

(No OTRA, `h_e(g) = (1/τ)·((Δφ_e)² − c − k·g_e^(γ−1))`, contínuo no
ortante; a hipótese de existência de solução é a mesma do artigo.) -/
theorem orthant_invariant {ι : Type*} [Fintype ι]
    (h : (ι → ℝ) → ι → ℝ) (hh : ∀ e, Continuous fun x : ι → ℝ => h x e)
    (g : ℝ → ι → ℝ) (hg : ∀ e, Differentiable ℝ fun t => g t e)
    (hsol : ∀ t e, HasDerivAt (fun t => g t e) (g t e * h (g t) e) t)
    (hg0 : ∀ e, 0 < g 0 e) : ∀ t e, 0 < g t e := by
  intro t e
  refine pos_solution_scalar_ode (fun s => h (g s) e) (fun s => g s e) ?_
    (fun s => hsol s e) (hg0 e) t
  exact (hh e).comp (continuous_pi fun i => (hg i).continuous)

/-! ### Item (3): convexidade estrita de F -/

/-- Item (3a): o termo de potência `x ↦ (k/γ)·x^γ` é estritamente convexo
em `[0,∞)` para `γ > 1` e `k > 0` (§2.3: segunda derivada positiva). -/
theorem strictConvexOn_powerTerm {γ k : ℝ} (hγ : 1 < γ) (hk : 0 < k) :
    StrictConvexOn ℝ (Set.Ici 0) fun x : ℝ => (k / γ) * x ^ γ := by
  have hγ0 : 0 < γ := zero_lt_one.trans hγ
  have hkγ : 0 < k / γ := div_pos hk hγ0
  refine ⟨convex_Ici _, fun x hx y hy hxy a b ha hb hab => ?_⟩
  have h := (strictConvexOn_rpow hγ).2 hx hy hxy ha hb hab
  simp only [smul_eq_mul] at h ⊢
  calc
    (k / γ) * (a * x + b * y) ^ γ < (k / γ) * (a * x ^ γ + b * y ^ γ) :=
      mul_lt_mul_of_pos_left h hkγ
    _ = a * ((k / γ) * x ^ γ) + b * ((k / γ) * y ^ γ) := by ring

/-- Item (3): a soma separável `g ↦ Σ_e g_e^γ` é estritamente convexa no
ortante — por coordenada vale `≤`, com `<` em pelo menos uma aresta
(quando `x ≠ y`). -/
theorem strictConvexOn_sum_rpow {ι : Type*} [Fintype ι] {γ : ℝ} (hγ : 1 < γ) :
    StrictConvexOn ℝ (Set.Ici 0) fun g : ι → ℝ => ∑ e, g e ^ γ := by
  refine ⟨convex_Ici _, fun x hx y hy hxy a b ha hb hab => ?_⟩
  simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
  have hx' : ∀ e, 0 ≤ x e := fun e => Pi.le_def.mp (Set.mem_Ici.mp hx) e
  have hy' : ∀ e, 0 ≤ y e := fun e => Pi.le_def.mp (Set.mem_Ici.mp hy) e
  obtain ⟨e0, he0⟩ : ∃ e, x e ≠ y e := by
    simpa [funext_iff, Classical.not_forall] using hxy
  have hle : ∀ e, (a * x e + b * y e) ^ γ ≤ a * (x e ^ γ) + b * (y e ^ γ) := fun e => by
    have h := (convexOn_rpow (le_of_lt hγ)).2 (Set.mem_Ici.mpr (hx' e))
      (Set.mem_Ici.mpr (hy' e)) ha.le hb.le hab
    simpa [smul_eq_mul] using h
  have hlt : (a * x e0 + b * y e0) ^ γ < a * (x e0 ^ γ) + b * (y e0 ^ γ) := by
    have h := (strictConvexOn_rpow hγ).2 (Set.mem_Ici.mpr (hx' e0))
      (Set.mem_Ici.mpr (hy' e0)) he0 ha hb hab
    simpa [smul_eq_mul] using h
  have hsum : ∑ e, (a * x e + b * y e) ^ γ < ∑ e, (a * x e ^ γ + b * y e ^ γ) :=
    Finset.sum_lt_sum (fun e _ => hle e) ⟨e0, Finset.mem_univ e0, hlt⟩
  rwa [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum] at hsum

/-- Escala por constante positiva preserva a convexidade estrita. -/
theorem strictConvexOn_pos_smul {ι : Type*} {s : Set (ι → ℝ)} {f : (ι → ℝ) → ℝ}
    (hf : StrictConvexOn ℝ s f) {c : ℝ} (hc : 0 < c) :
    StrictConvexOn ℝ s fun g => c * f g := by
  refine ⟨hf.1, fun x hx y hy hxy a b ha hb hab => ?_⟩
  have h := hf.2 hx hy hxy ha hb hab
  simp only [smul_eq_mul] at h ⊢
  calc
    c * f (a • x + b • y) < c * (a * f x + b * f y) := mul_lt_mul_of_pos_left h hc
    _ = a * (c * f x) + b * (c * f y) := by ring

/-- **Item (3): F estritamente convexa.** Com a hipótese explícita de
concavidade de J (condição de contorno, §2.6) e γ > 1, k > 0,

    F(g) = −J(g) + c·Σ_e g_e + (k/γ)·Σ_e g_e^γ

é estritamente convexa no ortante para qualquer c — donde, com
coercividade (item 4, pendente), unicidade do minimizador. -/
theorem strictConvexOn_F {ι : Type*} [Fintype ι]
    {γ k c : ℝ} (hγ : 1 < γ) (hk : 0 < k)
    (J : (ι → ℝ) → ℝ) (hJ : ConcaveOn ℝ (Set.Ici 0) J) :
    StrictConvexOn ℝ (Set.Ici 0)
      fun g : ι → ℝ => -J g + c * ∑ e, g e + (k / γ) * ∑ e, g e ^ γ := by
  -- −J convexa (pelo sinal da concavidade de J)
  have h1 : ConvexOn ℝ (Set.Ici 0) (-J) := neg_convexOn_iff.mpr hJ
  -- termo linear convexa (afim; vale com igualdade para qualquer a, b)
  have h2 : ConvexOn ℝ (Set.Ici 0) fun g : ι → ℝ => c * ∑ e, g e := by
    refine ⟨convex_Ici _, fun x hx y hy a b ha hb hab => ?_⟩
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    exact le_of_eq (calc
      c * ∑ e, (a * x e + b * y e) = c * (a * ∑ e, x e + b * ∑ e, y e) := by
        rw [Finset.sum_add_distrib]
        simp_rw [← Finset.mul_sum]
      _ = a * (c * ∑ e, x e) + b * (c * ∑ e, y e) := by ring)
  -- soma de potências estritamente convexa, reescalada por k/γ > 0
  have h3 : StrictConvexOn ℝ (Set.Ici 0)
      fun g : ι → ℝ => (k / γ) * ∑ e, g e ^ γ :=
    strictConvexOn_pos_smul (strictConvexOn_sum_rpow hγ)
      (div_pos hk (zero_lt_one.trans hγ))
  exact (h1.add h2).add_strictConvexOn h3
