/-
Item (4) do Teorema 1 — coercividade, minimizador e convergência
(com Mathlib; fecha o último item pendente de `provas.md` §2.4–§2.6).

§2.4 — coercividade parcial: F coerciva ⇒ subníveis limitados; com
continuidade, subníveis pré-compactos (Heine–Borel). Daí existência do
minimizador em subníveis não vazios e, pela convexidade estrita (item 3),
unicidade do minimizador.

§2.5/§2.6 — convergência assintótica condicional. O enunciado do Teorema 1
(`provas.md` §2) é condicional às hipóteses explícitas registradas aqui:

  * S subnível positivamente invariante e pré-compacto (§2.6.3);
  * minimizador `g*` de F em S (interior ao ortante, §2.6.4);
  * F diferenciável em S com gradiente contínuo (J ∈ C² no ortante);
  * lei de adaptação OTRA-γ com τ > 0 (item 2);
  * afastamento uniforme da fronteira: ∃ δ > 0, δ ≤ g_e(t) (§2.6.4).

A prova segue o espírito de LaSalle do §2.5: a monotonia de F (item 2)
dá o limite m = lim_t F(g(t)); a dissipação dF/dt = −(1/τ)·Σ_e g_e(∂_e F)²
é uniformemente negativa fora de F* + ε (gradiente não nulo por condição
de primeira ordem + compacidade do conjunto de recorrência), donde m = F*;
todo ponto de recorrência z satisfaz F(z) = F*, é portanto minimizador e,
pela convexidade estrita, z = g* — logo g(t) → g*.

Sem `sorry`; auditoria de axiomas na CI (raiz `Otra.Convergence`).
-/
import Mathlib
import Otra.Lyapunov

open intervalIntegral AffineMap
open scoped Topology

variable {ι : Type} [Fintype ι]

/-! ### §2.4: coercividade, existência e unicidade do minimizador -/

/-- **Coercividade (§2.4):** F(x) → +∞ quando ‖x‖ → +∞. -/
def Coercive (F : (ι → ℝ) → ℝ) : Prop :=
  ∀ M : ℝ, ∃ R : ℝ, ∀ x : ι → ℝ, R ≤ ‖x‖ → M ≤ F x

/-- Subnível de função coerciva é limitado. -/
theorem isBounded_sublevel_of_coercive {F : (ι → ℝ) → ℝ} (hF : Coercive F) (a : ℝ) :
    Bornology.IsBounded {x | F x ≤ a} := by
  obtain ⟨R, hR⟩ := hF (a + 1)
  refine Metric.isBounded_iff.2 ⟨2 * R, fun x hx y hy => ?_⟩
  have hxR : ‖x‖ < R := by
    by_contra h
    linarith [hR x (not_lt.mp h), Set.mem_setOf.mp hx]
  have hyR : ‖y‖ < R := by
    by_contra h
    linarith [hR y (not_lt.mp h), Set.mem_setOf.mp hy]
  calc dist x y ≤ dist x 0 + dist 0 y := dist_triangle _ _ _
    _ = ‖x‖ + ‖y‖ := by simp [dist_eq_norm]
    _ ≤ 2 * R := by linarith

/-- Subnível de função coerciva contínua é pré-compacto (Heine–Borel). -/
theorem isCompact_sublevel_of_coercive {F : (ι → ℝ) → ℝ} (hF : Coercive F)
    (hc : Continuous F) (a : ℝ) : IsCompact {x | F x ≤ a} := by
  refine Metric.isCompact_iff_isClosed_bounded.2 ⟨?_, isBounded_sublevel_of_coercive hF a⟩
  exact isClosed_le hc continuous_const

/-- **Existência do minimizador (§2.4):** F contínua atinge o mínimo em
subnível não vazio pré-compacto. -/
theorem exists_isMinOn_of_compact {F : (ι → ℝ) → ℝ} {S : Set (ι → ℝ)}
    (hne : S.Nonempty) (hS : IsCompact S) (hc : ContinuousOn F S) :
    ∃ x ∈ S, IsMinOn F S x :=
  LowerSemicontinuousOn.exists_isMinOn hne hS hc.lowerSemicontinuousOn

/-- **Unicidade do minimizador (§2.3 + §2.4):** F estritamente convexa no
ortante e S convexo contido no ortante ⇒ no máximo um minimizador. -/
theorem unique_minOn_of_strictConvexOn {F : (ι → ℝ) → ℝ} {S : Set (ι → ℝ)}
    (hconv : StrictConvexOn ℝ (Set.Ici 0) F) (hS : Convex ℝ S) (hS0 : S ⊆ Set.Ici 0)
    {x y : ι → ℝ} (hx : x ∈ S) (hy : y ∈ S)
    (hxm : IsMinOn F S x) (hym : IsMinOn F S y) : x = y := by
  by_contra hne
  set m : ι → ℝ := (1 / 2 : ℝ) • x + (1 / 2 : ℝ) • y with hmdef
  have hhalf : (0:ℝ) ≤ 1 / 2 := by norm_num
  have hmemS : m ∈ S := by
    rw [hmdef]
    exact hS hx hy hhalf hhalf (by ring)
  have hmemI : m ∈ Set.Ici 0 := by
    rw [hmdef]
    exact (convex_Ici (0 : ι → ℝ) : Convex ℝ (Set.Ici (0 : ι → ℝ))) (hS0 hx) (hS0 hy) hhalf
      hhalf (by ring)
  have hlt : F m < (1 / 2 : ℝ) • F x + (1 / 2 : ℝ) • F y := by
    rw [hmdef]
    have ha : (0:ℝ) < 1 / 2 := by norm_num
    have hb : (0:ℝ) < 1 / 2 := by norm_num
    have hab : (1 / 2 : ℝ) + 1 / 2 = 1 := by norm_num
    exact hconv.2 (hS0 hx) (hS0 hy) hne ha hb hab
  simp only [smul_eq_mul] at hlt
  have hxa : (1 / 2 : ℝ) * F x ≤ (1 / 2 : ℝ) * F m :=
    mul_le_mul_of_nonneg_left (hxm hmemS) hhalf
  have hya : (1 / 2 : ℝ) * F y ≤ (1 / 2 : ℝ) * F m :=
    mul_le_mul_of_nonneg_left (hym hmemS) hhalf
  have hdouble : (1 / 2 : ℝ) * F m + (1 / 2 : ℝ) * F m = F m := by ring
  linarith [hlt, hxa, hya, hdouble]

/-! ### Gradiente na forma soma -/

/-- Forma soma do gradiente de F: o funcional linear `v ↦ ∑ e, dF x e * v e`. -/
def gradCLM (dF : (ι → ℝ) → ι → ℝ) (x : ι → ℝ) : (ι → ℝ) →L[ℝ] ℝ :=
  ∑ e, dF x e • ContinuousLinearMap.proj e

@[simp] theorem gradCLM_apply (dF : (ι → ℝ) → ι → ℝ) (x v : ι → ℝ) :
    gradCLM dF x v = ∑ e, dF x e * v e := by
  simp [gradCLM, smul_eq_mul]

/-! ### Condição de primeira ordem de F convexa (§2.5) -/

/-- **Condição de primeira ordem.** Se F é convexa no ortante, diferenciável
em S ⊆ ortante (com gradiente `dF`), então para x, y ∈ S:

    F(y) ≥ F(x) + ∑_e dF x e * (y e − x e).

Prova: aplica a monotonicidade da derivada de F ∘ lineMap (função convexa
em [0,1]) à desigualdade da reta secante (MVT de Lagrange). -/
theorem firstOrder_convexOn {F : (ι → ℝ) → ℝ} {dF : (ι → ℝ) → ι → ℝ}
    {S : Set (ι → ℝ)} (hconv : ConvexOn ℝ (Set.Ici 0) F)
    (hFD : ∀ x ∈ S, HasFDerivAt F (gradCLM dF x) x)
    (hS : Convex ℝ S) (hS0 : S ⊆ Set.Ici 0)
    {x y : ι → ℝ} (hx : x ∈ S) (hy : y ∈ S) :
    F y ≥ F x + ∑ e, dF x e * (y e - x e) := by
  -- φ(t) = F(lineMap x y t) é convexa em [0,1]
  have hmem : ∀ t ∈ Set.Icc (0:ℝ) 1, lineMap x y t ∈ S := fun t ht =>
    hS.lineMap_mem hx hy ht
  have hmemI : ∀ t ∈ Set.Icc (0:ℝ) 1, lineMap x y t ∈ Set.Ici 0 := fun t ht =>
    hS0 (hmem t ht)
  have hφconv : ConvexOn ℝ (Set.Icc 0 1) (fun t : ℝ => F (lineMap x y t)) :=
    ⟨convex_Icc (0:ℝ) 1, fun a ha b hb c d hc hd hab =>
      (hconv.comp_affineMap (lineMap x y)).2 (hmemI a ha) (hmemI b hb) hc hd hab⟩
  -- diferenciável em [0,1]
  have hφd : ∀ t ∈ Set.Icc (0:ℝ) 1, DifferentiableAt ℝ (fun t : ℝ => F (lineMap x y t)) t := by
    intro t ht
    have hfd : HasFDerivAt F (gradCLM dF (lineMap x y t)) (lineMap x y t) :=
      hFD (lineMap x y t) (hmem t ht)
    have h1 : HasDerivAt (lineMap x y) (y - x) t := hasDerivAt_lineMap
    exact (HasFDerivAt.comp_hasDerivAt t hfd h1).differentiableAt
  -- derivada monotona + MVT: deriv φ 0 ≤ slope φ 0 1
  have hsl := hφconv.deriv_le_slope (by norm_num : (0:ℝ) ∈ Set.Icc 0 1)
    (by norm_num : (1:ℝ) ∈ Set.Icc 0 1) (by norm_num) (hφd 0 (by norm_num))
  -- computa slope e deriv
  have hslope : slope (fun t : ℝ => F (lineMap x y t)) 0 1 = F y - F x := by
    rw [slope_def_field]
    simp [lineMap_apply_one, lineMap_apply_zero]
  have hderiv : deriv (fun t : ℝ => F (lineMap x y t)) 0 = ∑ e, dF x e * (y e - x e) := by
    have hlm0 : lineMap x y (0:ℝ) = x := lineMap_apply_zero x y
    have hfd0 : HasFDerivAt F (gradCLM dF x) (lineMap x y (0:ℝ)) := by
      rw [hlm0]; exact hFD x hx
    have h1 : HasDerivAt (lineMap x y) (y - x) (0:ℝ) := hasDerivAt_lineMap
    have h := HasFDerivAt.comp_hasDerivAt (0:ℝ) hfd0 h1
    have hkey : deriv (fun t : ℝ => F (lineMap x y t)) 0 = gradCLM dF x (y - x) := by
      rw [show (fun t : ℝ => F (lineMap x y t)) = F ∘ lineMap x y from rfl]
      exact h.deriv
    simpa [gradCLM_apply] using hkey
  rw [hderiv, hslope] at hsl
  linarith

/-! ### §2.5: convergência assintótica (LaSalle) -/

/-- **Item (4) do Teorema 1 — convergência assintótica ao minimizador único.**

Hipóteses (condicionais, §2.6 de `provas.md`):

* `hconv` — F estritamente convexa no ortante (item 3, decorre de J côncava);
* `S` — subnível convexo, pré-compacto, contido no ortante (§2.6.3);
* `gstar` — minimizador de F em S (existência via `exists_isMinOn_of_compact`,
  unicidade via `unique_minOn_of_strictConvexOn`);
* `hFD`/`hdFc` — F diferenciável em S com gradiente contínuo (J ∈ C²);
* `hode` — lei de adaptação OTRA-γ: ġ_e = adaptVelocity τ g (∇F g) e;
* `huS` — subnível positivamente invariante ao longo da trajetória;
* `hδ` — afastamento uniforme da fronteira, ∃ δ > 0, δ ≤ g_e(t) (§2.6.4).

Conclusão: g(t) → gstar. -/
theorem tendsto_atTop_of_dissipation {τ : ℝ} (hτ : 0 < τ)
    {F : (ι → ℝ) → ℝ} (dF : (ι → ℝ) → ι → ℝ)
    {S : Set (ι → ℝ)} {gstar : ι → ℝ}
    (hconv : StrictConvexOn ℝ (Set.Ici 0) F)
    (hS : Convex ℝ S) (hS0 : S ⊆ Set.Ici 0)
    (hcomp : IsCompact S) (hgstarS : gstar ∈ S) (hgstarmin : IsMinOn F S gstar)
    (hdFc : Continuous dF)
    (hFD : ∀ x ∈ S, HasFDerivAt F (gradCLM dF x) x)
    (u : ℝ → ι → ℝ)
    (hode : ∀ t e, HasDerivAt (fun s => u s e)
      (adaptVelocity τ (u t) (dF (u t)) e) t)
    (huS : ∀ t, u t ∈ S)
    (hδ : ∃ δ > 0, ∀ t e, δ ≤ u t e) :
    Filter.Tendsto u Filter.atTop (𝓝 gstar) := by
  obtain ⟨δ, hδ0, hδle⟩ := hδ
  -- [1] F ∘ u diferenciável com derivada ≤ 0 (item 2)
  have hFt : ∀ t, HasDerivAt (fun s => F (u s))
      (∑ e, dF (u t) e * adaptVelocity τ (u t) (dF (u t)) e) t := fun t => by
    have hπ : HasDerivAt u (fun e => adaptVelocity τ (u t) (dF (u t)) e) t :=
      hasDerivAt_pi.mpr fun e => hode t e
    have hfd : HasFDerivAt F (gradCLM dF (u t)) (u t) := hFD (u t) (huS t)
    have h := HasFDerivAt.comp_hasDerivAt t hfd hπ
    rw [show (fun s => F (u s)) = F ∘ u from rfl]
    simpa [gradCLM_apply] using h
  have hdiff : Differentiable ℝ fun t => F (u t) := fun t => (hFt t).differentiableAt
  have hanti : Antitone (fun t => F (u t)) :=
    antitone_of_deriv_nonpos hdiff fun t => by
      rw [(hFt t).deriv]
      exact lyapunov_derivative_nonpos τ hτ (u t) (dF (u t))
        (fun e => le_trans (le_of_lt hδ0) (hδle t e))
  -- [2] F ∘ u limitado inferiormente por F gstar e com limite m
  have hbdd : BddBelow (Set.range fun t => F (u t)) :=
    ⟨F gstar, fun x hx => by
      obtain ⟨t, rfl⟩ := hx
      exact hgstarmin (huS t)⟩
  have hlim : Filter.Tendsto (fun t => F (u t)) Filter.atTop (𝓝 (⨅ t, F (u t))) :=
    tendsto_atTop_ciInf hanti hbdd
  set m : ℝ := ⨅ t, F (u t) with hmdef
  -- m ≤ F (u t) para todo t (monotonia + limite; evita lemas de iInf sobre ℝ)
  have hmle : ∀ t, m ≤ F (u t) := fun t => by
    by_contra h
    have hc : F (u t) < m := not_le.mp h
    have hnb : Set.Ioi (F (u t)) ∈ 𝓝 m := isOpen_Ioi.mem_nhds hc
    obtain ⟨N, hN⟩ := Filter.eventually_atTop.mp (hlim hnb)
    have h1 : F (u t) < F (u (max N t)) :=
      Set.mem_Ioi.mp (hN (max N t) (le_max_left N t))
    have h2 : F (u (max N t)) ≤ F (u t) := hanti (le_max_right N t)
    linarith
  -- F gstar ≤ m via o limite: caso contrário F (u t) < F gstar para t grande
  have hmg : F gstar ≤ m := by
    by_contra h
    have hm0 : m < F gstar := not_le.mp h
    have hnb : Set.Iio (F gstar) ∈ 𝓝 m := isOpen_Iio.mem_nhds hm0
    obtain ⟨N, hN⟩ := Filter.eventually_atTop.mp (hlim hnb)
    have hle : F gstar ≤ F (u N) := hgstarmin (huS N)
    linarith [Set.mem_Iio.mp (hN N (le_refl N))]
  -- [3] para todo ε > 0 existe t com F(g(t)) < F gstar + ε
  have happrox : ∀ ε > 0, ∃ t, F (u t) < F gstar + ε := by
    intro ε hε
    by_contra h
    push_neg at h -- h : ∀ t, F gstar + ε ≤ F (u t)
    -- conjunto de recorrência K = closure(range u) ⊆ S: compacto e não vazio
    have hKsub : closure (Set.range u) ⊆ S :=
      hcomp.isClosed.closure_subset_iff.2 fun x hx => by
        obtain ⟨t, rfl⟩ := hx
        exact huS t
    have hKcomp : IsCompact (closure (Set.range u)) :=
      hcomp.of_isClosed_subset isClosed_closure hKsub
    have hKne : (closure (Set.range u)).Nonempty :=
      Set.Nonempty.closure (Set.range_nonempty_iff_nonempty.mpr ⟨0⟩)
    -- F ≥ F gstar + ε em K (continuidade em pontos de K + pontos de recorrência)
    have hKge : ∀ x ∈ closure (Set.range u), F gstar + ε ≤ F x := by
      intro x hx
      have hxS : x ∈ S := hKsub hx
      have hcl : ClusterPt x (Filter.principal (Set.range u)) :=
        mem_closure_iff_clusterPt.mp hx
      have hcF : ContinuousAt F x := (hFD x hxS).continuousAt
      have himg : Filter.Tendsto F (Filter.principal (Set.range u))
          (Filter.principal (F '' Set.range u)) :=
        Filter.tendsto_principal_principal.mpr fun _ hx => Set.mem_image_of_mem F hx
      have hcm : ClusterPt (F x) (Filter.principal (F '' Set.range u)) :=
        ClusterPt.map hcl hcF himg
      have hmem : F x ∈ closure (F '' Set.range u) := mem_closure_iff_clusterPt.mpr hcm
      have hsub : F '' Set.range u ⊆ Set.Ici (F gstar + ε) := by
        rintro a ha
        obtain ⟨t, htr, rfl⟩ := ha
        obtain ⟨s, rfl⟩ := htr
        exact Set.mem_Ici.mpr (h s)
      exact Set.mem_Ici.mp (closure_minimal hsub isClosed_Ici hmem)
    -- gradiente não nulo em K: mínimo de ∑ (dF e)² é positivo
    have hgcont : Continuous fun x : ι → ℝ => ∑ e, dF x e ^ 2 :=
      continuous_finsetSum _ fun e _ => ((continuous_apply e).comp hdFc).pow 2
    obtain ⟨z₀, hz₀K, hz₀min⟩ :=
      LowerSemicontinuousOn.exists_isMinOn hKne hKcomp
        (hgcont.continuousOn.mono (Set.subset_univ _)).lowerSemicontinuousOn
    have hz₀S : z₀ ∈ S := hKsub hz₀K
    have hz₀pos : 0 < ∑ e, dF z₀ e ^ 2 := by
      by_contra hge
      push_neg at hge
      have hnn : 0 ≤ ∑ e, dF z₀ e ^ 2 :=
        Finset.sum_nonneg fun e _ => sq_nonneg _
      have hz0 : ∑ e, dF z₀ e ^ 2 = 0 := le_antisymm hge hnn
      have hall : ∀ e, dF z₀ e = 0 := fun e => by
        have hle : dF z₀ e ^ 2 ≤ ∑ e, dF z₀ e ^ 2 :=
          Finset.single_le_sum (fun e _ => sq_nonneg _) (Finset.mem_univ e)
        exact sq_eq_zero_iff.mp (le_antisymm (le_trans hle hz0.le) (sq_nonneg _))
      have hsum0 : ∑ e, dF z₀ e * (gstar e - z₀ e) = 0 :=
        Finset.sum_eq_zero fun e _ => mul_eq_zero.mpr (Or.inl (hall e))
      have hfo := firstOrder_convexOn hconv.convexOn hFD hS hS0 hz₀S hgstarS
      simp only [hsum0, add_zero] at hfo
      linarith [hKge z₀ hz₀K]
    -- dissipação uniforme: deriv (F ∘ u) t ≤ −(δ * ‖∇‖²(z₀)) / τ
    have hη : 0 < δ * ∑ e, dF z₀ e ^ 2 := mul_pos hδ0 hz₀pos
    have hdiss : ∀ t, deriv (fun s => F (u s)) t ≤ -(δ * ∑ e, dF z₀ e ^ 2) / τ := by
      intro t
      rw [(hFt t).deriv, lyapunov_derivative_identity τ hτ (u t) (dF (u t))]
      have hge : ∑ e, dF z₀ e ^ 2 ≤ ∑ e, dF (u t) e ^ 2 :=
        hz₀min (subset_closure ⟨t, rfl⟩)
      have hmul : δ * ∑ e, dF z₀ e ^ 2 ≤ ∑ e, u t e * dF (u t) e ^ 2 := by
        calc
          δ * ∑ e, dF z₀ e ^ 2 ≤ δ * ∑ e, dF (u t) e ^ 2 :=
            mul_le_mul_of_nonneg_left hge (le_of_lt hδ0)
          _ = ∑ e, δ * dF (u t) e ^ 2 := by rw [Finset.mul_sum]
          _ ≤ ∑ e, u t e * dF (u t) e ^ 2 :=
            Finset.sum_le_sum fun e _ =>
              mul_le_mul_of_nonneg_right (hδle t e) (sq_nonneg _)
      have hτ0 : 0 < 1 / τ := one_div_pos.mpr hτ
      calc
        -(1 / τ) * ∑ e, u t e * dF (u t) e ^ 2
            ≤ -(1 / τ) * (δ * ∑ e, dF z₀ e ^ 2) :=
          mul_le_mul_of_nonpos_left hmul (neg_nonpos.mpr (le_of_lt hτ0))
        _ = -(δ * ∑ e, dF z₀ e ^ 2) / τ := by ring
    -- integração: F(g(T)) ≤ F(g(0)) − (δ‖∇‖²(z₀)/τ)·T
    have hFT : ∀ T, 0 ≤ T → F (u T) ≤ F (u 0) - (δ * ∑ e, dF z₀ e ^ 2) / τ * T :=
      fun T hT0 => by
      have hcontFU : ContinuousOn (fun s => F (u s)) (Set.uIcc 0 T) :=
        fun t _ => (hFt t).continuousAt.continuousWithinAt
      have hderiv : ∀ x ∈ Set.Ioo (min 0 T) (max 0 T),
          HasDerivWithinAt (fun s => F (u s)) (deriv (fun s => F (u s)) x) (Set.Ioi x) x := by
        intro x _
        rw [(hFt x).deriv]
        exact (hFt x).hasDerivWithinAt
      have hc_u : Continuous u := continuous_pi fun e =>
        continuous_iff_continuousAt.mpr fun t => (hode t e).differentiableAt.continuousAt
      have hint : IntervalIntegrable (fun s => deriv (fun s => F (u s)) s)
          MeasureTheory.volume 0 T := by
        have hrepr : (fun s => deriv (fun s => F (u s)) s) =
            fun s => ∑ e, dF (u s) e * adaptVelocity τ (u s) (dF (u s)) e := by
          funext s
          rw [(hFt s).deriv]
        rw [hrepr]
        exact (continuous_finsetSum _ fun e _ =>
          (((continuous_apply e).comp hdFc).comp hc_u).mul
            ((((continuous_apply e).comp hc_u).mul
              (((continuous_apply e).comp hdFc).comp hc_u)).neg.div_const τ)
          ).intervalIntegrable (μ := MeasureTheory.volume) 0 T
      have hftc : ∫ s in 0..T, deriv (fun s => F (u s)) s =
          (fun s => F (u s)) T - (fun s => F (u s)) 0 :=
        intervalIntegral.integral_eq_sub_of_hasDeriv_right hcontFU hderiv hint
      have hmono : ∫ s in 0..T, deriv (fun s => F (u s)) s ≤
          ∫ s in 0..T, -(δ * ∑ e, dF z₀ e ^ 2) / τ :=
        intervalIntegral.integral_mono_on hT0 hint
          (continuous_const.intervalIntegrable (μ := MeasureTheory.volume) 0 T)
          (fun s _ => hdiss s)
      have hconst : ∫ s in 0..T, -(δ * ∑ e, dF z₀ e ^ 2) / τ =
          -((δ * ∑ e, dF z₀ e ^ 2) / τ * T) := by
        rw [intervalIntegral.integral_const]
        simp [smul_eq_mul, sub_zero]
        ring
      simp only at hftc
      linarith [hftc, hmono, hconst]
    -- escolhe T grande e contradiz h
    have hneη : δ * ∑ e, dF z₀ e ^ 2 ≠ 0 := ne_of_gt hη
    obtain ⟨T, hT⟩ : ∃ T, F (u T) < F gstar + ε := by
      by_cases hpos : 0 ≤ F (u 0) - (F gstar + ε) + 1
      · refine ⟨τ * (F (u 0) - (F gstar + ε) + 1) / (δ * ∑ e, dF z₀ e ^ 2), ?_⟩
        have hT0 : 0 ≤ τ * (F (u 0) - (F gstar + ε) + 1) / (δ * ∑ e, dF z₀ e ^ 2) :=
          div_nonneg (mul_nonneg (le_of_lt hτ) hpos) (le_of_lt hη)
        have h := hFT _ hT0
        have hcalc :
            (δ * ∑ e, dF z₀ e ^ 2) / τ *
              (τ * (F (u 0) - (F gstar + ε) + 1) / (δ * ∑ e, dF z₀ e ^ 2)) =
            F (u 0) - (F gstar + ε) + 1 := by
          field_simp [ne_of_gt hτ, hneη]
        linarith [h, hcalc]
      · push_neg at hpos
        exact ⟨0, by linarith⟩
    exact absurd hT (not_lt.mpr (h T))
  -- [4] m = F gstar
  have hm : m = F gstar := by
    refine le_antisymm ?_ hmg
    by_contra hlt
    push_neg at hlt
    obtain ⟨t, ht⟩ := happrox (m - F gstar) (sub_pos.mpr hlt)
    linarith [hmle t]
  -- [5] todo ponto de recorrência é gstar; logo u → gstar
  refine Filter.tendsto_def.2 fun s hs => ?_
  obtain ⟨ε, hε0, hεball⟩ := Metric.mem_nhds_iff.mp hs
  by_contra hnot
  have h : ∀ T, ∃ t, T ≤ t ∧ u t ∉ s :=
    Filter.frequently_atTop.mp (Filter.not_eventually.mp hnot)
  have hf : ∃ᶠ t in Filter.atTop, u t ∈ {x | x ∈ S ∧ ε ≤ dist x gstar} :=
    Filter.frequently_atTop.2 fun N => by
      obtain ⟨t, hN, hns⟩ := h N
      exact ⟨t, hN, ⟨huS t, by
        by_contra hd
        push_neg at hd
        exact hns (hεball (Metric.mem_ball.mpr hd))⟩⟩
  -- K_ε = {x ∈ S | ε ≤ dist x gstar}: compacto
  have hFε : IsCompact {x | x ∈ S ∧ ε ≤ dist x gstar} := by
    refine IsCompact.of_isClosed_subset hcomp ?_ fun x hx => hx.1
    exact IsClosed.inter hcomp.isClosed
      (isClosed_le continuous_const (continuous_id.dist continuous_const))
  obtain ⟨z, hzmem, hzcl⟩ :
      ∃ z ∈ {x | x ∈ S ∧ ε ≤ dist x gstar}, MapClusterPt z Filter.atTop u :=
    IsCompact.exists_mapClusterPt_of_frequently hFε hf
  have hzS : z ∈ S := hzmem.1
  have hzε : ε ≤ dist z gstar := hzmem.2
  -- F z = m (Route B: cluster point + bolas disjuntas, sem sequência)
  have hFzm : F z = m := by
    by_contra hne
    have h0 : 0 < dist (F z) m := dist_pos.mpr hne
    have hr0 : 0 < dist (F z) m / 2 := half_pos h0
    have hcFz : ContinuousAt F z := (hFD z hzS).continuousAt
    have hballz : ∀ᶠ y in 𝓝 z, F y ∈ Metric.ball (F z) (dist (F z) m / 2) :=
      hcFz.preimage_mem_nhds (Metric.ball_mem_nhds _ hr0)
    have hcl : ∃ᶠ t in Filter.atTop, F (u t) ∈ Metric.ball (F z) (dist (F z) m / 2) :=
      hzcl.frequently (p := fun y => F y ∈ Metric.ball (F z) (dist (F z) m / 2)) hballz
    have hev : ∀ᶠ t in Filter.atTop, F (u t) ∈ Metric.ball m (dist (F z) m / 2) :=
      Filter.mem_map.mp (hlim (Metric.ball_mem_nhds _ hr0))
    have hev' : ∃ N, ∀ t, N ≤ t → F (u t) ∈ Metric.ball m (dist (F z) m / 2) :=
      Filter.eventually_atTop.mp hev
    obtain ⟨N, hN⟩ := hev'
    obtain ⟨t, htN, ht⟩ := Filter.frequently_atTop.mp hcl N
    have hd1 : dist (F (u t)) (F z) < dist (F z) m / 2 := Metric.mem_ball.mp ht
    have hd2 : dist (F (u t)) m < dist (F z) m / 2 := Metric.mem_ball.mp (hN t htN)
    have htri : dist (F z) m ≤ dist (F z) (F (u t)) + dist (F (u t)) m := dist_triangle _ _ _
    linarith [dist_comm (F z) (F (u t))]
  have hFzg : F z = F gstar := hFzm.trans hm
  have hzmin : IsMinOn F S z := fun x hx => by
    rw [hFzg]
    exact hgstarmin hx
  -- contradição: gstar ≠ z e F estritamente convexa
  have hne : gstar ≠ z := fun he => by
    have := hzε
    rw [← he, dist_self] at this
    linarith
  have hhalf : (0:ℝ) ≤ 1 / 2 := by norm_num
  have hmidS : (1 / 2 : ℝ) • gstar + (1 / 2 : ℝ) • z ∈ S :=
    hS hgstarS hzS hhalf hhalf (by ring)
  have hmidI : (1 / 2 : ℝ) • gstar + (1 / 2 : ℝ) • z ∈ Set.Ici 0 :=
    (convex_Ici (0 : ι → ℝ) : Convex ℝ (Set.Ici (0 : ι → ℝ))) (hS0 hgstarS) (hS0 hzS) hhalf
      hhalf (by ring)
  have hlt2 : F ((1 / 2 : ℝ) • gstar + (1 / 2 : ℝ) • z) <
      (1 / 2 : ℝ) • F gstar + (1 / 2 : ℝ) • F z := by
    have ha : (0:ℝ) < 1 / 2 := by norm_num
    have hb : (0:ℝ) < 1 / 2 := by norm_num
    have hab : (1 / 2 : ℝ) + 1 / 2 = 1 := by norm_num
    exact hconv.2 (hS0 hgstarS) (hS0 hzS) hne ha hb hab
  simp only [smul_eq_mul] at hlt2
  have hmidgeq : (1 / 2 : ℝ) * F gstar + (1 / 2 : ℝ) * F z = F z := by
    rw [hFzg]
    ring
  have hz1 : F z ≤ F ((1 / 2 : ℝ) • gstar + (1 / 2 : ℝ) • z) := hzmin hmidS
  linarith [hz1, hFzg, hmidgeq]
