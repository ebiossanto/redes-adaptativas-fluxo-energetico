import Otra

/-!
Verificação executável do Teorema 2 corrigido numa rede de 3 arestas.

Caso c = 0, k = 1 (regra do meio): com g_e = 1 e (Δφ_e)² = 1 em cada aresta,
a dissipação D = Σ g·(Δφ)² = 3 coincide com k·Σ g² = 3.
-/

def main : IO Unit := do
  let E : List Nat := [0, 1, 2]
  let g : Nat → Rat := fun _ => 1
  let dphi : Nat → Rat := fun _ => 1
  let D : Rat := dissipation g dphi E
  let ksum : Rat := (1 : Rat) * List.sum (E.map (fun _ => (1 : Rat) * (1 : Rat)))
  IO.println "Rede demo (3 arestas, c=0, k=1, g=1, (dphi)^2=1):"
  IO.println s!"  D = {D}"
  IO.println s!"  k * Sum g^2 = {ksum}"
  IO.println "  (o teorema middle_rule garante D = k * Sum g^2)"
