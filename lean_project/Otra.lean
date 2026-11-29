/-
Formalização em Lean 4 (núcleo, sem dependências) do Teorema 2 corrigido
(revisão matemática de 2026-11-28) do modelo OTRA-γ.

Enunciado formalizado (caso γ = 2: custo linear c ≥ 0 e penalização quadrática k):

  Em todo equilíbrio interior, cada aresta satisfaz a identidade local
      (Δφ_e)² = c + k · g_e,
  e, portanto, somando sobre as arestas,
      D := Σ_e g_e · (Δφ_e)² = Σ_e (c · g_e + k · g_e²).

  (Esta é a forma expandida de D = c·Σ g_e + k·Σ g_e² = γ·C_γ + (1−γ)·c·Σ g_e
   para γ = 2; a equivalência com a soma separada é aritmética elementar.)

  No caso c = 0 (Corolário 2.2, "regra do meio" de Odum–Pinkerton),
      D = k · Σ_e g_e²,
  que, com a convenção M := (k/2) · Σ_e g_e², lê-se D = 2M.

  No caso c > 0 (Corolário 2.3) a identidade geral dá D = 2M − c·Σ g < 2M,
  portanto a regra D = 2M NÃO vale fora de c = 0.

Usamos ℚ (racionais exatos) e listas finitas de arestas. A identidade é
puramente algébrica e não requer Mathlib; o núcleo do Lean 4 basta.
-/

/-- Queda de potencial ao quadrado: (Δφ_e)². -/
def dphi_sq (dphi : Nat → Rat) (e : Nat) : Rat := dphi e * dphi e

/-- Dissipação de Joule: D = Σ_e g_e · (Δφ_e)². -/
def dissipation (g dphi : Nat → Rat) (E : List Nat) : Rat :=
  List.sum (E.map (fun e => g e * dphi_sq dphi e))

/-- Lado direito da identidade estacionária (γ = 2): Σ_e (c·g_e + k·g_e²). -/
def stationary_cost (g : Nat → Rat) (E : List Nat) (k c : Rat) : Rat :=
  List.sum (E.map (fun e => c * g e + k * (g e * g e)))

/-- Lema auxiliar: Σ_e (k · x_e) = k · Σ_e x_e. -/
theorem sum_mul_left (k : Rat) (x : Nat → Rat) (E : List Nat) :
    List.sum (E.map (fun e => k * x e)) = k * List.sum (E.map x) := by
  induction E with
  | nil => simp
  | cons e es ih =>
      simp only [List.map_cons, List.sum_cons, ih, Rat.mul_add]

/-- Teorema 2 (identidade estacionária, γ = 2).
    Em todo equilíbrio interior (toda aresta ativa e estacionária),
    a dissipação de Joule é igual ao custo estacionário Σ (c·g + k·g²). -/
theorem stationary_identity_gamma2
    (g dphi : Nat → Rat) (E : List Nat) (k c : Rat)
    (hstat : ∀ e : Nat, dphi_sq dphi e = c + k * g e) :
    dissipation g dphi E = stationary_cost g E k c := by
  unfold dissipation stationary_cost
  apply congrArg List.sum
  apply congrArg (fun h => E.map h)
  funext e
  rw [hstat e]
  rw [Rat.mul_add]
  rw [Rat.mul_comm (g e) c]
  rw [← Rat.mul_assoc (g e) k (g e)]
  rw [Rat.mul_comm (g e) k]
  rw [Rat.mul_assoc k (g e) (g e)]

/-- Corolário 2.2 (regra do meio, c = 0): D = k · Σ_e g_e². -/
theorem middle_rule
    (g dphi : Nat → Rat) (E : List Nat) (k : Rat)
    (hstat : ∀ e : Nat, dphi_sq dphi e = k * g e) :
    dissipation g dphi E = k * List.sum (E.map (fun e => g e * g e)) := by
  have hgen : ∀ e : Nat, dphi_sq dphi e = (0 : Rat) + k * g e := by
    intro e
    rw [hstat e]
    rw [Rat.zero_add]
  have h := stationary_identity_gamma2 g dphi E k 0 hgen
  calc
    dissipation g dphi E = stationary_cost g E k 0 := h
    _ = List.sum (E.map (fun e => k * (g e * g e))) := by
        unfold stationary_cost
        apply congrArg List.sum
        apply congrArg (fun h => E.map h)
        funext e
        simp only [Rat.zero_mul, Rat.zero_add]
    _ = k * List.sum (E.map (fun e => g e * g e)) := sum_mul_left k (fun e => g e * g e) E

-- ---------------------------------------------------------------------------
-- Verificação executável (sanity check) numa rede de 3 arestas.
--   c = 0, k = 1, g_e = 1, (Δφ_e)² = k · g_e = 1  ⇒  D = 3 = k · Σ g².
-- ---------------------------------------------------------------------------

-- `dissipation` da rede de demonstração.
#eval dissipation (fun _ => (1 : Rat)) (fun _ => (1 : Rat)) [0, 1, 2]

-- `k · Σ g²` da rede de demonstração.
#eval (1 : Rat) * List.sum ([0, 1, 2].map (fun _ => (1 : Rat) * (1 : Rat)))

-- ---------------------------------------------------------------------------
-- Instâncias concretas (provas fechadas, sem `sorry`) dos teoremas acima.
-- ---------------------------------------------------------------------------

/-- Regra do meio numa rede de 3 arestas (c = 0, k = 1, g = 1, (Δφ)² = 1). -/
example : dissipation (fun _ => (1 : Rat)) (fun _ => (1 : Rat)) [0, 1, 2]
            = (1 : Rat) * List.sum ([0, 1, 2].map (fun _ => (1 : Rat) * (1 : Rat))) := by
  exact middle_rule (fun _ => (1 : Rat)) (fun _ => (1 : Rat)) [0, 1, 2] (1 : Rat) (by
    intro e
    rfl)

/-- Identidade geral (c = 1, k = 1, g = 3, (Δφ)² = 4, uma aresta): D = Σ(c·g + k·g²).

    Nota: a aritmética concreta de ℚ não é redutível pelo núcleo (`Rat.mul` é
    opaca para `rfl`/`decide` no Lean 4.36), de modo que esta instância fechada
    usa `native_decide`. A CI roda `axiom-audit` com `Lean.ofReduceBool` na
    allowlist explícita; `sorryAx` e axiomas caseiros continuam bloqueados. -/
example : dissipation (fun _ => (3 : Rat)) (fun _ => (2 : Rat)) [0]
            = stationary_cost (fun _ => (3 : Rat)) [0] (1 : Rat) (1 : Rat) := by
  native_decide

