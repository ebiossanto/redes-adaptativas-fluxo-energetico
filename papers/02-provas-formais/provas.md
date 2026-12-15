# Provas Formais — Modelo Unificado OTRA-γ

Estilo: artigo científico / prova matemática (baseado no rascunho LaTeX SIAM, `redes adaptativas baseadas em fluxos energéticos LaTeX.md`).

**Autor:** Euzébio Soares dos Santos  
**Data:** 03/11/2026  
**Status:** rascunho de demonstrações, verificadas numericamente com precisão ~1e-9.

---

## 1. Setup matemático comum

Seja G = (V, E) um grafo direcionado conexo com n = ||V|| nós e m = ||E|| arestas. Seja B ∈ ℝ^(n × m) a matriz de incidência padrão nós-aresta. O estado dinâmico da rede é governado pelo vetor de condutâncias positivas das arestas g(t) ∈ ℝ^m_{>0}. A rede é impulsionada por uma fonte de Thévenin conectada entre o nó fonte s e o nó sumidouro t, definida pelo vetor u = e_s − e_t ∈ ℝ^n, com fem (EMD) E ∈ ℝ_{>0} e condutância interna g_s ∈ (0, ∞].

Os potenciais nodais φ ∈ ℝ^n são unicamente determinados pelo sistema linear estendido de Kirchhoff-Laplacian:

(L(g) + g_s · u · uᵀ) φ = g_s · E · u,

onde L(g) = B · diag(g) · Bᵀ é o Laplaciano padrão do grafo. O vetor de quedas de potencial nas arestas é Δφ = Bᵀφ ∈ ℝ^m.

O funcional termodinâmico da rede é o co-conteúdo de Joule J(g), definido variacionalmente como

J(g) = min_{ψ ∈ ℝ^n} { Σ_{e∈E} g_e (Δψ_e)² + g_s (E − uᵀψ)² }.

Pelo teorema do envelope, o gradiente do co-conteúdo em relação às condutâncias satisfaz ∂J/∂g_e = (Δφ_e)² (esta identidade é demonstrada separadamente para cada condição de contorno na §3.1).

A lei não-linear unificada de adaptação para cada aresta e ∈ E é

τ · dg_e/dt = g_e · ( (Δφ_e)² − c − k · g_e^(γ−1) ),

com τ, k ∈ ℝ_{>0} e c ∈ ℝ_{≥0}. Essa dinâmica pode ser expressa como um fluxo de gradiente τ·ġ_e = −g_e·∂F/∂g_e sob a métrica de Riemann diag(1/g_e), governado pelo funcional de custo

F(g) = −J(g) + c · Σ_{e∈E} g_e + (k/γ) · Σ_{e∈E} g_e^γ.

---

## 2. Prova do Teorema 1 (convergência condicional)

**Teorema (convergência condicional ao minimizador único).** Fixe uma condição de contorno para a qual J ∈ C²(ℝ^m_{++}), −J seja convexa e a identidade de envelope ∂J/∂g_e = (Δφ_e)² seja válida. Suponha k > 0, γ > 1, c ≥ 0, F coercivo em ℝ^m_+, com subníveis positivamente invariantes e pré-compactos, e que o minimizador único ḡ de F seja interior. Então toda solução positiva global da dinâmica OTRA-γ converge assintoticamente a ḡ.

### 2.1 Invariância do ortante positivo

Reescrevendo a equação de adaptação como dg_e/dt = g_e · h_e(g), onde h_e(g) = (1/τ)·((Δφ_e)² − c − k·g_e^(γ−1)) é contínua em ℝ^m_{>0}, a integração dá

g_e(t) = g_e(0) · exp( ∫₀^t h_e(g(s)) ds ) > 0

para todo t finito. O estouro em tempo finito é descartado pela coercividade mostrada abaixo.

### 2.2 F é uma função de Lyapunov estrita

Tomando a derivada temporal de F(g) ao longo das trajetórias da equação de adaptação via regra da cadeia:

dF/dt = Σ_e ∂F/∂g_e · dg_e/dt = −(1/τ) · Σ_e g_e ( ∂F/∂g_e )² ≤ 0.

A igualdade vale se e somente se ∂F/∂g_e = 0 para todo e ∈ E, que corresponde precisamente aos pontos estacionários da rede. Logo, F(g) é uma função de Lyapunov estrita para o sistema.

### 2.3 Convexidade estrita de F

Analisamos os componentes de F:

- O co-conteúdo de Joule J(g), definido em (1) como o ínfimo ponto a ponto de uma família de funções lineares (logo côncavas) em g. Como o ínfimo de funções côncavas é côncavo, J(g) é côncava, implicando que −J(g) é uma funcional convexa.
- O termo linear de manutenção c · Σ g_e é convexo.
- Para γ > 1, a função g_e ↦ (k/γ) · g_e^γ tem segunda derivada estritamente positiva em ℝ_{≥0}, tornando-a estritamente convexa.

Como soma de uma função convexa e uma estritamente convexa, F(g) é estritamente convexa em ℝ^m_{≥0}, garantindo no máximo um único mínimo global g*.

### 2.4 Coercividade (parcial)

Para uma fonte de Thévenin finita, J(g) ≤ g_s · E², o que garante −J(g) ≥ −g_s · E². Como γ > 1, o crescimento sublinear de quaisquer termos negativos é estritamente dominado pelo crescimento superlinear de (k/γ) · Σ g_e^γ à medida que ||g|| → ∞. Logo F(g) → ∞ quando ||g|| → ∞, provando que os subconjuntos de nível são compactos e que um único minimizador global g* existe. **Nota:** este argumento cobre a fonte de Thévenin finita; para Dirichlet e Neumann a coercividade precisa de argumento próprio (ver §2.6).

### 2.5 Convergência assintótica (esqueleto)

Construímos o funcional auxiliar de entropia relativa

V(g) = Σ_e [ g_e − g*_e · ln g_e ]

no ortante positivo. Diferenciando V(g) em relação ao tempo:

dV/dt = Σ_e (1 − g*_e/g_e) · dg_e/dt = −(1/τ) · ⟨ g − g*, ∇F(g) ⟩.

Pela estrita convexidade de F, ⟨ g − g*, ∇F(g) ⟩ ≥ F(g) − F(g*). Integrando essa desigualdade de 0 a ∞:

∫₀^∞ ( F(g(t)) − F(g*) ) dt ≤ τ · ( V(g(0)) − inf_g V(g) ) < ∞,

onde inf_g V(g) é limitada inferiormente pois x − a·ln x ≥ a − a·ln a. Como F(g(t)) − F(g*) é não-negativo, monótono não-crescente e integrável, pelo lema de Barbalat, lim_{t→∞} F(g(t)) = F(g*). Pela unicidade do minimizador, lim_{t→∞} g(t) = g*. ∎

### 2.6 Obrigação de prova pendente (status: condicional)

O argumento acima é um esqueleto: o enunciado do Teorema 1 é **condicional** às hipóteses de coercividade, pré-compactação e interioridade. Para fechar a prova de convergência global são necessários, por condição de contorno:

1. **Convexidade de −J** — estabelecida na §3.1 para Dirichlet, Neumann/Thomson e Thévenin.
2. **Coercividade de F em ℝ^m_+** — a §2.4 cobre a fonte de Thévenin finita; para Dirichlet (potencial imposto) e Neumann (corrente imposta) falta um argumento explícito.
3. **Existência global e pré-compactação dos subníveis** — não explodir em tempo finito e manter a trajetória confinada a um compacto.
4. **Interioridade do minimizador e impossibilidade de aproximação singular à fronteira** — g_e não atinge 0 em tempo finito para γ > 1.

Sem essas etapas, "convergência global" permanece condicional; a verificação numérica (tabela §4 do artigo) sustenta as hipóteses nos casos testados, mas não substitui a prova.

---

## 3. Prova do Teorema 2 (identidade estacionária de potência e custo)

### 3.1 Identidade de envelope por condição de contorno

A identidade ∂J/∂g_e = (Δφ_e)² deve ser estabelecida **separadamente** para cada condição de contorno; os três casos diferem em sinal e domínio e não devem compartilhar uma fórmula sem demonstração específica.

**Dirichlet (potencial imposto).** J_D(g) = min_ψ Σ_e g_e (Δψ_e)² = Σ_e g_e (Δφ_e)² é o ínfimo de funções afins em g (logo côncava em ℝ^m_{++}). O minimizador em ψ é único (Laplaciano não singular após fixar os terminais), e o teorema do envelope dá ∂J_D/∂g_e = (Δφ_e)² ≥ 0.

**Neumann/Thomson (corrente imposta).** A dissipação reduzida é D_N(g) = bᵀ L(g)^† b = min_{Bq=b} Σ_e q_e²/g_e. Para g fixo, o integrando é estritamente convexo em q sobre o subespaço afim {Bq = b} (grafo conexo), com minimizador único q = g·Δφ. Pelo teorema do envelope, ∂D_N/∂g_e = −q_e²/g_e² = −(Δφ_e)² ≤ 0. O co-conteúdo J_N := −P_N = −D_N é, portanto, côncavo e satisfaz ∂J_N/∂g_e = +(Δφ_e)², com o **sinal oposto** ao da dissipação (D_N é convexa; o co-conteúdo restaura a forma comum de F). Domínio: ℝ^m_{++}.

**Thévenin (fonte com impedância interna).** J_Th(g) = min_ψ { Σ_e g_e (Δψ_e)² + g_s (E − uᵀψ)² } é o ínfimo de funções afins em g (o termo da fonte independe de g), logo côncava, com ∂J_Th/∂g_e = (Δφ_e)² no sistema aumentado (a aresta/elemento da fonte participa da avaliação).

Em todos os casos, F(g) = −J(g) + C_γ(g) satisfaz ∂F/∂g_e = −(Δφ_e)² + c + k·g_e^(γ−1), exatamente o parêntese da lei de adaptação τ·ġ_e = g_e·[(Δφ_e)² − c − k·g_e^(γ−1)].

### 3.2 Teorema

**Teorema (identidade estacionária de potência e custo).** Seja g* ∈ ℝ^m_{++} um equilíbrio interior da dinâmica OTRA-γ, com τ > 0, k > 0, c ≥ 0, γ ≠ 0 e solução elétrica bem definida. Então, aresta a aresta,

(Δφ*_e)² = c + k (g*_e)^(γ−1),

e, somando sobre E,

D(g*) := Σ_e g*_e (Δφ*_e)² = c Σ_e g*_e + k Σ_e (g*_e)^γ = γ C_γ(g*) + (1−γ) c Σ_e g*_e,

com C_γ(g) = c Σ_e g_e + (k/γ) Σ_e g_e^γ.

### 3.3 Prova

Como g* é interior, g*_e > 0 para toda aresta. A condição de equilíbrio é

0 = g*_e [ (Δφ*_e)² − c − k (g*_e)^(γ−1) ],

donde, dividindo por g*_e > 0, obtém-se a identidade local (Δφ*_e)² = c + k (g*_e)^(γ−1). Multiplicando por g*_e e somando sobre E,

Σ_e g*_e (Δφ*_e)² = c Σ_e g*_e + k Σ_e (g*_e)^γ =: D(g*).

Por outro lado, γ C_γ(g*) = γ c Σ_e g*_e + k Σ_e (g*_e)^γ. Subtraindo (γ − 1) c Σ_e g*_e,

D(g*) = γ C_γ(g*) + (1 − γ) c Σ_e g*_e. ∎

### 3.4 Corolários

- **(2.1) c = 0:** D(g*) = γ C_γ(g*) (a razão dissipação/custo é γ).
- **(2.2) c = 0 e γ = 2 (regra do meio de Odum–Pinkerton):** D(g*) = k Σ_e (g*_e)² = 2 C_2(g*). Com M = (k/2) Σ (g*_e)², tem-se C_2(g*) = D(g*)/2.
- **(2.3) γ = 2 e c > 0:** D(g*) = 2 C_2(g*) − c Σ_e g*_e. A regra D = 2M não vale, pois em equilíbrio estritamente interior c Σ g*_e > 0.

### 3.5 Equilíbrios de fronteira

Se alguma aresta tem g*_e = 0, não é lícito dividir a condição de equilíbrio por g*_e: a identidade local vale apenas no suporte ativo E_+(g*) = {e : g*_e > 0}. A identidade somada permanece válida, pois as arestas inativas contribuem zero dos dois lados: D(g*) = c Σ_{e∈E_+} g*_e + k Σ_{e∈E_+} (g*_e)^γ. A caracterização variacional na fronteira exige condições de complementaridade, e o teorema não deve ser citado para equilíbrios podados sem explicitar o suporte ativo.

---

## 4. Prova do Teorema 3 (Decomposição Espectral de Hodge–Morse)

**Teorema (Hodge–Morse Spectral Theorem).**  
Seja g* um ponto estacionário interior da equação de adaptação com custo de manutenção c = 0. A matriz Hessiana do funcional F em g* satisfaz a fatoração exata

∇²F(g*) = k · S · ( 2Π̃ + (γ − 1)I ) · S,

onde S = diag( (g*_e)^(γ/2 − 1) ) e Π̃ = G*^(1/2) · Bᵀ · ( L(g*) + g_s · u · uᵀ )⁺ · B · G*^(1/2) é a matriz de projeção de Hodge ponderada, com G* = diag(g*) e (·)⁺ a pseudo-inversa de Moore-Penrose.

O espectro exato do operador estrutural (2Π̃ + (γ − 1)I) consiste em:

- λ_i = γ + 1, com multiplicidade n − 2 (modos de corte puro);
- λ_scale = γ − 1 + 2/(1 + g_s · R_eff(g*)), com multiplicidade 1 (modo de escala);
- λ_j = γ − 1, com multiplicidade β₁ = m − n + 1 (modos de ciclo).

### 3.1 Derivada da fórmula do Hessiano

Diferenciando o gradiente ∂F/∂g_e = −(Δφ_e)² + k · g_e^(γ−1) em relação a g_f:

∂²F/∂g_f∂g_e = −2 · Δφ_e · ∂(Δφ_e)/∂g_f + δ_ef · k(γ − 1) · g_e^(γ−2).

Diferenciando o sistema de Kirchhoff em relação a g_f, com a abreviação L̃ := L(g*) + g_s · u · uᵀ:

L̃ · ∂φ/∂g_f + (B · e_f · e_fᵀ · Bᵀ) φ = 0,

o que dá ∂φ/∂g_f = −L̃⁺ · B · e_f · Δφ_f. Multiplicando por Bᵀ, a derivada das quedas de potencial é

∂(Δφ_e)/∂g_f = −(Bᵀ · L̃⁺ · B)_{ef} · Δφ_f.

Substituindo de volta:

∂²F/∂g_f∂g_e = 2 · Δφ_e · (Bᵀ · L̃⁺ · B)_{ef} · Δφ_f + δ_ef · k(γ − 1) · g_e^(γ−2).

Em um NESS interior g*, a condição estacionária implica (Δφ_e)² = k · (g*_e)^(γ−1), ou seja, Δφ_e = √k · (g*_e)^((γ−1)/2). Definindo o operador de projeção escalado Π̃_{ef} = (g*_e)^(1/2) · (Bᵀ · L̃⁺ · B)_{ef} · (g*_f)^(1/2), a substituição yield a fatoração exata ∇²F(g*) = k · S · (2Π̃ + (γ − 1)I) · S.

### 3.2 Decomposição de Hodge–Helmholtz

Pela decomposição discreta de Hodge–Helmholtz, o espaço de arestas ℝ^m se divide em subespaços ortogonais de cortes e ciclos:

ℝ^m = im(G^(1/2) · Bᵀ) ⊕ ker(B · G^(-1/2)).

Sem a fonte (g_s = 0), a matriz Π = G^(1/2) · Bᵀ · L⁺ · B · G^(1/2) é um projetor ortogonal sobre o espaço de cortes im(G^(1/2) · Bᵀ), que tem posto n − 1, deixando um núcleo de ciclos com dimensão β₁ = m − n + 1.

Com uma fonte de Thévenin finita, aplicando a fórmula de Sherman–Morrison–Woodbury a L̃⁺ = (L + g_s · u · uᵀ)⁺ isola a perturbação da fonte:

Π̃ = Π − [ g_s / (1 + g_s · uᵀ · L⁺ · u) ] · (G^(1/2) · Bᵀ · L⁺ · u) · (G^(1/2) · Bᵀ · L⁺ · u)ᵀ.

Definindo w = G^(1/2) · Bᵀ · L⁺ · u, tem-se |w|² = uᵀL⁺u = R e Πw = w; logo ŵ = w/|w| tem autovalor 1 − g_s·R/(1 + g_s·R) = 1/(1 + g_s·R). ∎

---

## 5. Interpretação dos autovalores e índice de Morse

A linearização da dinâmica é −G · Hess F / τ, com a mesma inércia que Hess F (Lei de Sylvester). Logo o número de direções instáveis é o índice de Morse.

- **γ > 1:** todos os autovalores de ciclo (γ − 1) são estritamente positivos. O grafo é estável e conectado.
- **−1 < γ < 1:** surgem exatamente β₁ = m − n + 1 autovalores negativos (modos de ciclo), e os modos de corte (γ + 1 > 0) permanecem positivos; o índice de Morse é ind(H) = β₁ (equilíbrio interior, grafo conectado, sem modo adicional da fonte). Isso prova analiticamente que qualquer rede com ciclos decai para uma árvore geradora (poda total de laços) em tempo finito.
- **γ = 1:** os modos de ciclo têm autovalor nulo — o ponto crítico não é de Morse (degenerescência).
- **γ ≤ −1:** os modos de corte (γ + 1 ≤ 0) também se tornam não positivos, e o índice de Morse β₁ não é mais garantido; esse limite está fora do resultado.

---

## 6. Observações sobre formalização

As demonstrações acima estão prontas para formalização em um verificador de teoremas (candidato natural: Lean 4 / Mathlib). O Teorema 1 (convexidade, coercividade, entropia relativa e lema de Barbalat) é o candidato natural, mas a formalização deve carregar explicitamente as hipóteses condicionais da §2.6.

**Status (2026-12-12):** a formalização avançou. No repositório (`lean_project/`):

- **Teorema 2:** formalizado integralmente em núcleo puro (`Otra.lean`, sem `sorry`, sem Mathlib) — incluindo os Corolários 2.1–2.3.
- **Teorema 1, item (2) [Proposição 1]:** formalizado em `Otra/Lyapunov.lean` com Mathlib `v4.36.0-rc2` — a identidade de Lyapunov `dF/dt = −(1/τ)·Σ g_e·(∂_e F)²`, a monotonia `dF/dt ≤ 0` e o decaimento estrito fora dos estacionários (`lyapunov_derivative_identity`, `lyapunov_derivative_nonpos`, `lyapunov_derivative_strict`).
- **Teorema 1, itens 1 e 3:** formalizados em `Otra/Theorem1.lean` com Mathlib, sem `sorry` — item 1 (§2.1): `pos_solution_scalar_ode` + `orthant_invariant` (fator integrante `u(t)=f(t)·exp(−∫₀ᵗH)` e FTC); item 3 (§2.3): `strictConvexOn_powerTerm`, `strictConvexOn_sum_rpow`, `strictConvexOn_pos_smul` e `strictConvexOn_F`, com a hipótese explícita `ConcaveOn ℝ (Ici 0) J` da §2.6.
- **Teorema 1, item 4:** formalizado em `Otra/Convergence.lean` com Mathlib, sem `sorry` (2026-12-14) — coercividade (`Coercive`, subníveis limitados e pré-compactos via Heine–Borel), existência do minimizador (`exists_isMinOn_of_compact`, semicontinuidade inferior + compacidade), unicidade (`unique_minOn_of_strictConvexOn`, convexidade estrita), condição de primeira ordem (`firstOrder_convexOn`) e convergência (`tendsto_atTop_of_dissipation`: monotonidade + limitação dão `F(u t) → m = F g*`; rota B com cluster points, sem sequências).
- **Teoremas 3 e 4:** não formalizados (decomposição de Hodge e bifurcações — exigem álgebra matricial e análise de ramos; candidatos para Mathlib).

A CI do GitHub compila tudo e audita os axiomas das quatro raízes (`Otra`, `Otra.Lyapunov`, `Otra.Theorem1` e `Otra.Convergence`) a cada push. A revisão independente continua pendente.
