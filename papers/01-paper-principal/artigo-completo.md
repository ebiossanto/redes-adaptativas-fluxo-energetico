# Redes Adaptativas por Fluxo de Energia: um modelo de gradiente inspirado em Onsager, Prigogine e Odum, com teoremas de Lyapunov, índice de Morse de Hodge e bifurcações exatas

**Euzébio Soares dos Santos**  
Versão de trabalho consolidada — 18/12/2026 (base de 29/11/2026, com F2-2 e F2-3 incorporados)  
Repositório: https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico  

> **Nota de método e de destino (18/12/2026):** as demonstrações e o código foram produzidos com apoio de IA e verificados numericamente (script anexo, precisão ~1e-9 nos espectros). Isso não substitui revisão por pares. Por decisão do autor, este trabalho **não será submetido** a arXiv, periódico ou outro canal de publicação: o objetivo é terminá-lo e aprender com ele. O texto é um arquivo de conclusão e aprendizagem, com o estado de cada resultado declarado (provado, condicional, aguardando validação humana ou em análise).

---

## Resumo

Propomos uma lei de adaptação única para as condutâncias de uma rede resistiva descentralizada excitada por uma fonte de Thévenin (fem E, condutância interna g_s):

τ·ġ_e = g_e · (Δφ_e² − c − k·g_e^(γ−1))

A lei é um fluxo de gradiente, com mobilidade g_e, do funcional F(g) = −J(g) + c·Σg + (k/γ)·Σg^γ, em que J é o co-conteúdo de Joule. Principais resultados:

(i) Para γ > 1, F é estritamente convexo; sob as hipóteses de convexidade de −J, coercividade de F e minimizador interior (a demonstrar por condição de contorno), toda solução positiva global converge ao único minimizador (Teorema 1, **convergência condicional**); o modelo do rascunho inicial (γ = 2, c = 0) está nesse caso e, portanto, **não possui bifurcações**.

(ii) Todo equilíbrio interior da lei adaptativa satisfaz a identidade estacionária D = γ·C_γ + (1−γ)·c·Σg, entre a dissipação de Joule D e o custo estrutural C_γ (Teorema 2). A "regra do meio" de Odum–Pinkerton — dissipação = 2 × custo de manutenção — emerge dessa identidade como caso especial exato quando c = 0 e γ = 2 (Corolário 2.2); para c > 0 vale D = 2M − c·Σg e a regra deixa de valer. Com potencial imposto o NESS maximiza a potência líquida (Odum); com corrente imposto minimiza dissipação + manutenção (Prigogine/Thomson): duas faces de um mesmo F.

(iii) O Hessiano de F em qualquer estado estacionário interior é congruente a 2Π̃ + (γ − 1)I, onde Π̃ vem da decomposição de Hodge (corte ⊕ ciclo) do espaço de arestas; o índice de Morse é o número de ciclos independentes β₁ = m − n + 1 para −1 < γ < 1 (com γ = 1 degenerado e γ ≤ −1 sem garantia de índice), e a instabilidade dos modos de ciclo ocorre exatamente em γ_c = 1 (Teorema 3).

(iv) Pontos críticos exatos: γ_c = 1 (laços); γ_c = (g_s·R − 1)/(g_s·R + 1) (modo de escala); dobra em E_c = (2√k/(1 + γ))·[g_s(1 − γ)/(1 + γ)]^((γ − 1)/2); transcrítica em V_c = N·√c (Teorema 4).

(v) A memória de Caputo troca a relaxação exponencial por uma lei de potência t^(−α) (Proposição 6); perto de um mínimo interior não degenerado, a energia quadrática do fluxo fracionário linearizado é não crescente e decai como t^(−2α) (Proposição 6.1, item F2-2, provada em 18/12/2026). A monotonia global do fluxo fracionário não linear e a positividade g > 0 nesse regime permanecem abertas.

(vi) Acoplamento antissimétrico (Casimir) à esquerda, no sentido de Onsager L = S + A — modelo A, τ·ġ = −(D(g) + ΩA)∇F — preserva Ḟ ≤ 0 e os estacionários e é **incondicionalmente estável** em equilíbrio interior não degenerado, para todo m e todo Ω, sem bifurcação de Hopf (Teorema 7, item F2-3). A forma à direita — modelo B, τ·ġ = −(I − ΩJ)D∇F, fora do quadro de Onsager — tem, em m = 2, Hopf exato em Ω_c = tr(DH)/tr(JDH) quando tr(JDH) > 0.

(vii) Estado de formalização e dos itens em aberto: os quatro itens do Teorema 1 estão formalizados em Lean 4/Mathlib sem `sorry`, **condicionais sob hipóteses explícitas** — a formalização não deriva essas hipóteses do funcional/rede concretos. A dobra em redes gerais (F2-1) tem prova escrita para c = 0 (revisão técnica 12/12/2026) e para c > 0 (`docs/teoria-aberto` §1.2, 21/12/2026), mas ambas aguardam **validação humana do autor** antes de serem citadas como resultado do artigo. As extensões γ_e/c_e heterogêneos por aresta, modo Neumann + γ ≥ 1 e bacias de atração foram fechadas em 23/12/2026 (`docs/teoria-aberto` §1.4–§1.6, chave `sec13`, `tests/test_sec13.py`, `fig8_basins`) — verificação numérica completa, mesma ressalva de validação humana. A versão estocástica (F2-4) foi fechada em 23/12/2026: lei estacionária corrigida e escape de Kramers confirmado numericamente (ver `docs/teoria-aberto-desenvolvimento-continuidade.md` §4.2).

**Palavras-chave:** redes adaptativas, fluxo de energia, termodinâmica de processos irreversíveis, estruturas dissipativas, princípio da potência máxima, Onsager, Prigogine, Odum, Lyapunov, decomposição de Hodge, bifurcação, computação resiliente.

---

## 1. Introdução

Redes adaptativas são sistemas cujos nós e ligações modificam sua própria topologia e condutividade em resposta ao fluxo de energia ou informação que nelas passa. Exemplos abrangem redes elétricas, redes de transporte biológico (veias de folhas, sistemas vasculares), redes ecológicas e redes de comunicação.

Três tradições teóricas clássicas descrevem fenômenos relacionados, mas historicamente foram tratadas como separadas:

1. A **termodinâmica linear de processos irreversíveis** de Lars Onsager, que relaciona fluxos e forças termodinâmicas por coeficientes de acoplamento simétricos.
2. As **estruturas dissipativas** de Ilya Prigogine, que explicam a auto-organização de sistemas abertos longe do equilíbrio.
3. O **princípio da potência máxima** de Howard T. Odum, segundo o qual sistemas naturais tendem a maximizar o processamento de potência útil, com eficiência ótima próxima de 1/2.

Este trabalho enquadra essas três tradições como inspirações complementares de um mesmo modelo de gradiente: a partir de uma única lei de adaptação de condutâncias, derivamos um funcional de custo F(g) cujos minimizadores descrevem o Estado Estacionário Fora do Equilíbrio (NESS) da rede. Não se trata de um axioma de "unificação" das três tradições — que são historiograficamente distintas e em parte conflitantes (ver `docs/revisao-bibliografica-formal.md`) — mas de um único modelo que as toma como referências. Demonstramos, sob hipóteses explicitadas, a convergência ao único minimizador (Teorema 1, condicional), a estabilidade espectral via decomposição de Hodge, uma identidade estacionária exata entre dissipação e custos — da qual a regra do meio de Odum–Pinkerton emerge no caso quadrático sem custo linear — e pontos críticos exatos de bifurcação.

O rascunho inicial deste projeto propunha simulações de rede de três nós e a noção de "bifurcação de Prigogine" induzida por ruído. Mostramos aqui que essa interpretação não se sustenta para o modelo linear (γ = 2, c = 0), que tem minimizador único e estável (sem bifurcação, Teorema 3); bifurcações exigem extensões com custo côncavo (γ < 1), custo linear de manutenção (c > 0) ou impedância de fonte finita.

---

## 2. O modelo OTRA-γ (gradiente com três inspirações)

### 2.1 Definição da rede e da fonte

Seja G = (V, E) um grafo conexo com n nós e m arestas. Seja B a matriz de incidência n × m e g ∈ ℝ^m o vetor de condutâncias positivas das arestas. A matriz Laplaciana da rede é

L(g) = B · diag(g) · Bᵀ.

Uma fonte de Thévenin liga os nós s e t, com vetor u = e_s − e_t, fem E ∈ ℝ_{>0} e condutância interna g_s ∈ (0, ∞]. Os potenciais nodais φ ∈ ℝ^n resolvem o sistema estendido de Kirchhoff:

(L(g) + g_s·u·uᵀ) φ = g_s · E · u,

e as quedas de potencial nas arestas são Δφ = Bᵀφ.

### 2.2 Co-conteúdo de Joule e identidade de envelope (por condição de contorno)

A identidade de envelope ∂J/∂g_e = (Δφ_e)² deve ser estabelecida **separadamente** para cada condição de contorno; os três casos diferem no sinal e no domínio do funcional, e não devem compartilhar uma fórmula sem demonstração específica.

**(a) Potencial imposto (Dirichlet).** Com os potenciais dos terminais fixados, define-se

J_D(g) = min_ψ Σ_{e∈E} g_e (Δψ_e)² = Σ_{e∈E} g_e (Δφ_e)²,

mínimo ponto a ponto de funções afins em g. Logo J_D é **côncava** em g e, pelo teorema do envelope, ∂J_D/∂g_e = (Δφ_e)² ≥ 0 em todo ℝ^m_{++}.

**(b) Corrente imposta (Neumann/Thomson).** Fixadas injeções b com 1ᵀb = 0, a dissipação reduzida é

D_N(g) = bᵀ L(g)^† b = min_{Bq=b} Σ_{e∈E} q_e²/g_e,

convexa em g, com ∂D_N/∂g_e = −q_e²/g_e² = −(Δφ_e)² ≤ 0 (envelope sobre o minimizador único do princípio de Thomson). O **co-conteúdo** é J_N := −P_N = −D_N, de modo que ∂J_N/∂g_e = +(Δφ_e)² e o funcional F = −J + C_γ mantém a **mesma forma** nos três casos. Minimizar F_N = D_N + C_γ é o problema de Thomson com custo — a face dual da maximização de J_D − C_γ do caso Dirichlet.

**(c) Fonte de Thévenin.** J_Th(g) = min_ψ { Σ_{e∈E} g_e (Δψ_e)² + g_s (E − uᵀψ)² } é côncava e satisfaz ∂J_Th/∂g_e = (Δφ_e)², com a rede acoplada à fonte no sistema aumentado (a condutância g_s e a fem E da fonte participam da avaliação); os limites g_s → ∞ (Dirichlet) e g_s → 0 com I = g_s·E fixo (Neumann) são tomados no sistema aumentado.

Em todos os casos, F(g) = −J(g) + C_γ(g) satisfaz ∂F/∂g_e = −(Δφ_e)² + c + k·g_e^(γ−1), exatamente o parêntese da lei de adaptação.

### 2.3 Lei de adaptação

A condutância de cada aresta evolui segundo

τ · dg_e/dt = g_e · ( (Δφ_e)² − c − k · g_e^(γ−1) ),

com τ > 0, k > 0, c ≥ 0 e γ > 0.

O termo (Δφ_e)² é a potência útil direcionadora; c·g_e é o custo linear de manutenção; k·g_e^γ é o termo de desgaste/dano (quadrático para γ = 2, côncavo do tipo volume para γ < 1).

### 2.4 Funcional de custo e fluxo de gradiente

Definimos

F(g) = −J(g) + c · Σ g_e + (k/γ) · Σ g_e^γ.

Então a dinâmica pode ser escrita como um fluxo de gradiente com métrica diag(1/g_e):

τ · dg_e/dt = −g_e · ∂F/∂g_e.

O parêntese c·Σg + (k/γ)·Σg^γ representa o custo de manutenção da rede; γ = 2 recupera o "dano quadrático" do rascunho inicial, enquanto γ < 1 modela custos côncavos típicos de redes de transporte biológico.

---

## 3. Resultados

### Teorema 1 (Lyapunov e convergência condicional)

Fixe uma condição de contorno para a qual J ∈ C²(ℝ^m_{++}), −J seja convexa e a identidade de envelope ∂J/∂g_e = (Δφ_e)² seja válida (ver §2.2). Suponha k > 0, γ > 1, c ≥ 0, F coercivo em ℝ^m_+, com subníveis positivamente invariantes e pré-compactos, e que o minimizador único ḡ de F seja interior. Então:

1. g_e(t) > 0 para todo t finito e a solução é global (não explode em tempo finito);
2. dF/dt = −(1/τ) · Σ g_e (∂_eF)² ≤ 0, com igualdade só em pontos estacionários (Proposição 1);
3. F é estritamente convexa e possui um único minimizador ḡ em ℝ^m_+;
4. toda solução positiva global converge: g(t) → ḡ.

**Esqueleto de demonstração.** (1) segue de ġ_e = g_e·h_e(g), com h contínua no ortante, e da coercividade. (2) é a Proposição 1. Para (3): (k/γ)·g^γ é estritamente convexa para k > 0 e γ > 1; somada a −J convexa e ao termo linear, torna F estritamente convexa; a coercividade dá existência e a convexidade estrita dá unicidade. Para (4): F decresce ao longo da trajetória e a confina a um subnível pré-compacto; o princípio de invariância de LaSalle coloca o conjunto ω-limite em {dF/dt = 0}; estando a trajetória e ḡ no interior, dF/dt = 0 implica ∇F = 0; a convexidade estrita dá ∇F = 0 ⇔ g = ḡ; logo g(t) → ḡ.

**Status: condicional.** A demonstração completa exige, para cada condição de contorno: (a) convexidade de −J (estabelecida no §2.2); (b) coercividade de F em ℝ^m_+; (c) existência global e pré-compactação dos subníveis; (d) interioridade do minimizador e impossibilidade de aproximação singular à fronteira (g_e não atinge 0 em tempo finito para γ > 1). Sem essas etapas, "convergência global" permanece **condicional** — a verificação numérica (§4) sustenta as hipóteses nos casos testados, mas não substitui a prova.

**Observação (poda):** arestas com Δφ_e → 0 no NESS decaem como g ≈ 1/(k·t), algebricamente, não exponencialmente.

### Teorema 2 (identidade estacionária de potência e custo)

Seja g* um equilíbrio interior da dinâmica OTRA-γ (g*_e > 0 para toda aresta), com τ > 0, k > 0, c ≥ 0, γ ≠ 0 e solução elétrica bem definida. Então, aresta a aresta,

(Δφ*_e)² = c + k·(g*_e)^(γ−1),

e, somando sobre E,

D(g*) := Σ_e g*_e (Δφ*_e)² = c·Σ_e g*_e + k·Σ_e (g*_e)^γ = γ·C_γ(g*) + (1−γ)·c·Σ_e g*_e,

em que C_γ(g) = c·Σ g_e + (k/γ)·Σ g_e^γ é o custo estrutural.

**Demonstração.** Sendo g* interior, divide-se a condição de equilíbrio 0 = g*_e[(Δφ*_e)² − c − k(g*_e)^(γ−1)] por g*_e > 0, obtendo a identidade local. Multiplicando por g*_e e somando, Σ g*_e(Δφ*_e)² = cΣ g*_e + kΣ(g*_e)^γ = D(g*). Como γ·C_γ = γcΣg*_e + kΣ(g*_e)^γ, subtraindo (γ−1)cΣg*_e obtém-se D = γC_γ + (1−γ)cΣg*_e. ∎

**Corolários:**

- **(2.1) Custo puramente homogêneo (c = 0):** D(g*) = γ·C_γ(g*). A razão dissipação/custo vale γ em qualquer equilíbrio interior.
- **(2.2) Regra do meio de Odum–Pinkerton (c = 0 e γ = 2):** D(g*) = k·Σ(g*_e)² = 2·C_2(g*). Definindo M := (k/2)·Σ(g*_e)², a dissipação estacionária é exatamente 2M: **metade da dissipação coincide com o custo quadrático de manutenção** (eficiência 1/2).
- **(2.3) Custo linear presente (γ = 2, c > 0):** D(g*) = 2·C_2(g*) − c·Σ g*_e < 2·C_2(g*). A regra D = 2M **não vale** para c > 0, pois em equilíbrio estritamente interior c·Σg* > 0.

**Consequências (sob as hipóteses do Corolário 2.2, c = 0, γ = 2):**
- **Caso Dirichlet:** F = −P_V + M, logo o NESS maximiza a potência líquida P_V − M, e nesse máximo P_V − M = P_V/2: eficiência 1/2, o resultado de Odum–Pinkerton e o teorema de máxima transferência de potência (Jacobi) emergindo como identidade exata, sem hipótese sobre a topologia.
- **Caso Neumann:** F = P_N + M, logo o NESS minimiza dissipação + manutenção (Thomson–Prigogine).
- A impedância g_s interpola os dois regimes com a mesma lei de adaptação.

**Equilíbrios de fronteira.** Se alguma aresta tem g*_e = 0, não é lícito dividir a condição de equilíbrio por g*_e. Nesse caso a identidade local vale apenas no suporte ativo E_+(g*) = {e : g*_e > 0}; a identidade somada D(g*) = c·Σ_{e∈E_+} g*_e + k·Σ_{e∈E_+}(g*_e)^γ permanece válida (arestas inativas contribuem zero dos dois lados). O Teorema 2 não deve ser citado para equilíbrios podados sem explicitar o suporte ativo.

**O que o Teorema 2 não afirma:** não prova existência, unicidade ou estabilidade do equilíbrio; a regra do meio não é válida para γ e c arbitrários; a identidade é estacionária (não vale em transientes); e não transforma o princípio da potência máxima em lei termodinâmica universal, nem identifica produção de entropia sem unidades e temperatura explicitadas.

### Teorema 3 (Hodge–Morse)

Seja g* um ponto estacionário interior com c = 0 (orientando cada aresta no sentido Δφ_e > 0). Então

Hess F(g*) = k · S · (2Π̃ + (γ − 1)I) · S,

com S = diag((g*_e)^(γ/2 − 1)) e Π̃ = G*^(1/2) · Bᵀ · (L(g*) + g_s·u·uᵀ)⁺ · B · G*^(1/2), o projetor de Hodge ponderado.

O espectro de (2Π̃ + (γ − 1)I) é exatamente:

| Modo | Autovalor | Multiplicidade |
|------|-----------|----------------|
| Corte puro | γ + 1 | n − 2 |
| Modo de escala | γ − 1 + 2/(1 + g_s·R_eff) | 1 |
| Ciclo | γ − 1 | β₁ = m − n + 1 |

No limite Neumann (ν = 1) há n − 1 autovalores γ + 1; no limite Dirichlet (ν = 0) há β₁ + 1 autovalores γ − 1.

**Corolários:**
- Para γ > 1, todo estacionário interior não degenerado é estável (todos os autovalores positivos).
- Para −1 < γ < 1, todo estacionário interior não degenerado de um grafo conectado tem índice de Morse ind(H) = β₁ = m − n + 1 (modos de ciclo com autovalor γ − 1 < 0; modos de corte com γ + 1 > 0), desde que não haja modo adicional da fonte. Em γ = 1 os modos de ciclo têm autovalor nulo (o ponto não é de Morse), e para γ ≤ −1 os modos de corte também se tornam não positivos — esses limites estão fora do resultado. Isso explica, com limiar exato, a supressão de laços em redes de custo côncavo (redes de transporte biológico): estados estáveis com −1 < γ < 1 exigem arestas podadas (as arestas extinguem em tempo finito, pois ġ ≈ −k·g^γ).

### Teorema 4 (pontos críticos exatos)

**(a) Laços: γ_c = 1**, independente de E, I e g_s. Em γ = 1 o núcleo tem dimensão β₁ (degenerescência). Para dois canais paralelos, a assimetria |g₁ − g₂|/(g₁ + g₂) é 1 para γ < 1, 0 para γ > 1, e neutra em γ = 1.

**(b) Modo de escala: γ_c = 1 − 2ν = (g_s·R − 1)/(g_s·R + 1)**, com R = R_eff no NESS. O casamento de impedâncias (g_s·R = 1) dá γ_c = 0.

**(c) Dobra (saddle-node), um canal, fonte de Thévenin, γ < 1.**  
F(g) = −E²·g_s·g/(g + g_s) + (k/γ)·g^γ. A condição F′ = F″ = 0 dá

g_c = g_s · (1 − γ)/(1 + γ),  
E_c = (2√k/(1 + γ)) · [g_s · (1 − γ)/(1 + γ)]^((γ − 1)/2).

Para E < E_c, g = 0 é o único atrator. Para E > E_c coexistem g = 0 (estável), um ramo interior estável e uma separatriz instável: **biestabilidade e histerese**. Exemplo: γ = 0,5, k = 1, g_s = 1 dá E_c = 1,7548.

**(d) Emergência por transcrítica (Dirichlet, γ = 2, c > 0).**  
Uma cadeia de N arestas em série tem estacionário g* = ((V/N)² − c)/k, existente sse V > V_c = N · √c. Canais paralelos desacoplam sob Dirichlet, e o canal mais curto emerge primeiro (seleção de caminho mínimo, à la Physarum).

### Proposição 5 (reversibilidade e irreversibilidade)

1. Com acoplamento de Onsager L = S + A (S simétrica ≽ 0, A antissimétrica), a produção de entropia σ = xᵀLx = xᵀSx ≥ 0: a parte antissimétrica (giroscópica/Casimir) não produz entropia.
2. **Seta do tempo na adaptação:** Ḟ = −τ · Σ ġ_e²/g_e ≤ 0, estrito fora de estacionários. Não há órbitas periódicas nem recorrência: a reversão temporal de uma trajetória não-estacionária aumentaria F, logo não é solução.
3. Acoplamento de Casimir **à esquerda** (modelo A, §3.1 abaixo) mantém Ḟ ≤ 0 e o conjunto de estacionários e não perde estabilidade linear; oscilação amortecida pode aparecer. A perda de estabilidade prevista em versões anteriores desta proposição corresponde ao modelo B (à direita, fora de Onsager), não ao modelo A — correção registrada em 14–15/12/2026.

### Teorema 7 (Casimir/Hopf — F2-3, fechado em 15/12/2026)

Sejam D(g) = diag(g) ≻ 0, A antissimétrica (Aᵀ = −A), Ω ∈ ℝ e g* equilíbrio interior não degenerado, H = Hess F(g*) ≻ 0.

**Modelo A (Onsager, à esquerda):** τ·ġ = −(D(g) + ΩA)∇F(g). Então Ḟ = −(1/τ)∇FᵀD∇F ≤ 0 exatamente (pois ∇FᵀA∇F = 0), os estacionários são os mesmos do fluxo de gradiente (D + ΩA é invertível) e o linearizado −(D* + ΩA)H é Hurwitz para **todo m e todo Ω**: por similaridade, os autovalores de (D* + ΩA)H são os de S + ΩB, com S = H^{1/2}D*H^{1/2} ≻ 0 simétrica e B = H^{1/2}AH^{1/2} antissimétrica; para autovetor x, Re λ = x*Sx/(x*x) > 0. Logo **não há Hopf dentro do quadro de Onsager**; por LaSalle, com subníveis pré-compactos, o fluxo converge para {∇F = 0} mesmo com acoplamento. Oscilação amortecida é possível; perda de convergência ao minimizador, só por mudança de bacias em F não convexa (γ < 1).

**Modelo B (fora de Onsager, à direita):** τ·ġ = −(I − ΩJ)D∇F, com J = [[0,−1],[1,0]] em m = 2. A parte simétrica D − (Ω/2)[J,D] não é sempre definida e Ḟ pode ser positivo. Como det = (1 + Ω²)·det D·det H > 0 sempre, a estabilidade equivale a tr(DH) − Ω·tr(JDH) > 0: se tr(JDH) > 0 há **Hopf exato em Ω_c = tr(DH)/tr(JDH)**; se tr(JDH) = (d₁ − d₂)H₁₂ = 0 (simetria d₁ = d₂ ou desacoplamento H₁₂ = 0), é estável para todo Ω. O Hopf exige assimetria e acoplamento.

Verificação numérica (`tests/test_casimir_hopf.py`, chave `hopf`, Fig. 6): modelo A com m = 2 e m = 4, Ω ∈ [0,50], max Re λ < 0 em toda a grade; modelo B com k = [1,2]: Ω_c predito e numérico 6,000, Re(λ) em Ω_c da ordem de 1e−16; k = [1,4]: Ω_c = 3,333; k = [1,1]: sem Hopf. Caso fracionário (Matignon, §3.4 do doc de continuidade, Fig. 7): Ω_c(α) **≥** Ω_c(1) — a ordem fracionária *adia* o Hopf (6,000 → 10,16 → 32,13 → ∞), com limiar α_min = 0,8767 abaixo do qual o modelo B é estável para todo Ω. Em aberto: a dinâmica não linear do modelo B perto de Ω_c (ciclo limite?). Prova e detalhes em `docs/teoria-aberto-desenvolvimento-continuidade.md` §3.

### Proposição 6 (memória fracionária de Caputo)

Substituindo τ·ġ por τ^α · D^α_t g (0 < α < 1), perto de g* cada modo satisfaz

ε_i(t) = E_α(−λ_i·t^α/τ^α) · ε_i(0),

e E_α(−x) ~ 1/(x·Γ(1−α)) para x → ∞. Logo ||g − g*|| ~ t^(−α): **relaxação em lei de potência**, com tempo de relaxação divergente (envelhecimento). Testes numéricos (losango, Neumann, γ = 2, esquema L1) deram inclinações log-log −0,915, −0,712 e −0,495 para α = 0,9, 0,7, 0,5 (reproduzíveis com `python otra_unified.py frac`).

### Proposição 6.1 (monotonia local de F no fluxo fracionário — F2-2, provada em 18/12/2026)

Seja F ∈ C² perto de um mínimo interior não degenerado g* (H = Hess F(g*) ≻ 0, γ ≥ 1) e o fluxo fracionário linearizado τ^α·D_t^α ε = −M·H·ε, com ε = g − g*, M = diag(g*) ≻ 0 e α ∈ (0,1]. Então: (1) a solução exata é ε(t) = E_α(−t^α·M·H/τ^α)·ε₀; (2) M·H tem autovalores reais λᵢ > 0 (é semelhante a M^{1/2}HM^{1/2} ≻ 0); (3) autovetores de M·H com autovalores distintos são H-ortogonais (de Hvᵢ = λᵢM^{−1}vᵢ segue (λᵢ − λⱼ)vᵢᵀM^{−1}vⱼ = 0), e blocos degenerados admitem base H-ortonormal; (4) a energia quadrática F(g(t)) − F* = ½·Σᵢ cᵢ²(vᵢᵀHvᵢ)·E_α(−λᵢt^α/τ^α)² + O(‖ε‖³) é **não crescente**, pois x ↦ E_α(−x) é positiva e decrescente para α ∈ (0,1] (monotonia completa, Pollard 1948); (5) F(g(t)) − F* ~ C·t^(−2α), C > 0. O sentido de "local" é o do resto O(‖ε‖³) controlado perto de g*; a monotonia vale exatamente para a energia quadrática do fluxo linearizado.

Verificação numérica (bloco `prop22` da chave `frac`, `tests/test_fractional.py`): erro do lemma de ortogonalidade 4,0e−16; λ = {0,629961; 1,889882 (×3)}; F modal não crescente para α ∈ {1,0; 0,9; 0,7; 0,5}; inclinações tardias −1,841/−1,435/−0,993 contra −2α = −1,8/−1,4/−1,0. O backend de Mittag-Leffler (`ml_neg`) usa série em precisão adaptativa (mpmath), com α decimal exato. **Permanecem abertos:** a monotonia global do fluxo fracionário não linear e a positividade g > 0 nesse regime. Prova completa em `docs/teoria-aberto-desenvolvimento-continuidade.md` §2.2.

---

## 4. Verificação numérica

O script anexo `otra_unified.py` (pasta `codigo/`) reproduz os teoremas com precisão ≤ 3e-9:

| Verificação | Resultado |
|-------------|-----------|
| Teo. 1: F(t) em 3 modos de fonte × 6 condições iniciais (7 nós, 12 arestas) | Maior aumento de F = 0; resíduo ≤ 1,7e-2 ao minimizador em T = 60 (convergência assintótica — evidência numérica; a prova condicional do Teorema 1 é analítica) |
| Teo. 2 (caso c=0, γ=2): P_diss vs k·Σg² | Igualdade exata (identidade analítica); numericamente ≤ 1,3e-8 nos 3 modos (tolerância do otimizador) |
| Teo. 2 (geral): D = γ·C + (1−γ)·c·Σg em equilíbrios com c>0 e/ou γ≠2 | Resíduo ≤ 5,1e-11; |D − 2C| = 0,12–0,73 (a exigência D=2C falha fora de c=0, γ=2) |
| Identidade de envelope ∂J/∂g = (Δφ)² nos 3 modos (diferenças finitas) | Erro ≤ 4,2e-10 |
| Teo. 3: γ = 1,5, 6 nós, 9 arestas, β₁ = 4 | Autovalores γ−1 = 0,5 (×4) e γ+1 = 2,5 (×5), erro ~1e-9 |
| Teo. 3: γ = 0,5, losango (β₁ = 1) | −0,5 e 1,5 (×3), conforme predito |
| Teo. 3: Thevenin γ = 0,7, g_s·R = 0,19978 | −0,3; 1,36697 (predito 1,36697); 1,7 (×2); erro máx. 2,9e-9 |
| Teo. 4(a): garfo | Assimetria 1 / 0,01 / 0 para γ<1 / =1 / >1 |
| Teo. 4(c): dobra | E_c = 1,7548; bacias de atração conforme previsto |
| Teo. 4(d): transcrítica | Erro ≤ 1,2e-4, V_c = N√c |
| Prop. 6 | Inclinações −0,915 / −0,712 / −0,495 |
| Prop. 6.1 (F2-2) | Lemma de ortogonalidade 4,0e−16; F modal não crescente (α = 1,0/0,9/0,7/0,5); inclinações −1,841/−1,435/−0,993 vs −2α |
| Teo. 7 (F2-3) | Modelo A: max Re λ < 0, Ω ∈ [0,50], m = 2 e 4; modelo B: Ω_c = 6,000 (k=[1,2]), 3,333 (k=[1,4]), sem Hopf se simétrico |
| Lean 4 | Teorema 2 (núcleo puro) e itens 1–4 do Teorema 1 formalizados sem `sorry`, **condicionais sob hipóteses explícitas**; auditoria de axiomas na CI |
| F2-1 | Dobra em redes gerais (c = 0 e c > 0): prova escrita + revisão técnica (12/12/2026 e 21/12/2026); extensões §1.4–§1.6 (γ_e/c_e por aresta, Neumann + γ ≥ 1, bacias) fechadas em 23/12/2026 com `sec13`/`test_sec13.py`/`fig8_basins`; **validação humana pendente** — não citada como resultado fechado |
| F2-4 | Versão estocástica (Gibbs/Kramers): ✅ fechado em 23/12/2026 (lei `π ∝ g⁻²e^{−βℱ}` corrigida + Arrhenius R² = 0,9988) |

Limitação: no esquema L1 explícito com passo h = 0,2 e α = 0,5, F não é monótona: o aumento máximo é 3,7e-2 (ocorre no 2º passo; o 1º passo diminui F) — artefato de discretização; com h ≤ 0,1, F é monótona (verificado: max ΔF ≤ −2,7e-7). A monotonia **local** contínua está provada (Proposição 6.1); a monotonia **global** do fluxo fracionário não linear não está provada neste trabalho.

**Figuras.** O script gera também as Figs. 1–6 (em `figuras/`, formatos PNG/SVG/PDF):

**Fig. 1** — Monotonicidade de F(t) − F\* nos 3 modos de fonte (Teorema 1).

![Fig. 1 — F(t) − F* em escala log](figuras/fig1_lyapunov.png)

**Fig. 2** — Perda de simetria em dois canais paralelos (Neumann): limiar exato γ_c = 1 (Teorema 4a).

![Fig. 2 — assimetria vs γ](figuras/fig2_pitchfork.png)

**Fig. 3** — Emergência de canais numa cadeia: transcrítica exata em V_c = N√c (Teorema 4d).

![Fig. 3 — transcrítica](figuras/fig3_chain.png)

**Fig. 4** — Diagrama de bifurcação da dobra exata, com E_c e ramos estável/instável (Teorema 4c).

![Fig. 4 — dobra](figuras/fig4_fold.png)

**Fig. 5** — Relaxação exponencial (α = 1) × lei de potência (α < 1) e monotonia de F (Proposição 6).

![Fig. 5 — relaxação fracionária](figuras/fig5_fractional.png)

**Fig. 6** — Casimir/Hopf (Teorema 7): max Re λ do modelo A (sempre negativo) e do modelo B, com Ω_c marcado.

![Fig. 6 — Casimir/Hopf](figuras/fig6_casimir_hopf.png)

**Fig. 7** — Casimir/Hopf fracionário (Matignon, §3.4): a ordem fracionária adia o Hopf — Ω_c(α) ≥ Ω_c(1), com limiar α_min.

![Fig. 7 — Matignon fracionário](figuras/fig7_matignon_frac.png)

**Fig. 8** — Bacias de atração (§1.6 do doc de continuidade): grade 12×12 de condições iniciais em `het_trap` com E = 1,15 E_c — exatamente dois atraidores (extinção × ramo ativo I+), F monotone em toda trajetória e a sela I− como separatriz.

![Fig. 8 — bacias de atração](figuras/fig8_basins.png)

---

## 5. Discussão e trabalho relacionado

**Sobre a "bifurcação de Prigogine."** O rascunho inicial afirmava que ruído amplificado numa bifurcação de Prigogine reconfiguraria a rede. Corrigimos: Prigogine não maximiza dissipação longe do equilíbrio (Glansdorff–Prigogine dão apenas uma desigualdade). O modelo γ = 2, c = 0 não bifurca. Bifurcações genuínas requerem γ < 1, c > 0 ou impedância de fonte.

**Relação com redes de transporte biológico.** A poda de laços para γ < 1 (Teorema 3, corolário c) está em linha com trabalhos de Bohn & Magnasco, Katifori et al., Corson, Hu & Cai, que mostram danos e flutuações induzindo laços em redes ótimas — aqui derivado de um limiar exato de índice de Morse.

**Relação com Physarum e caminhos mínimos.** A emergência do canal mais curto sob Dirichlet (Teorema 4d) ecoa Bonifaci, Mehlhorn & Varma (Physarum computa caminhos mínimos) e Tero et al. (design de redes adaptativas inspirado em biologias).

**Fronteira com a literatura recente (revisão bibliográfica formal: `docs/revisao-bibliografica-formal.md`).** Dhanuka, Flamholz, Murugan & Goyal (2025) descrevem uma transição **discontínua** collapse→NESS acima de um drive crítico em "living circuits" (limiar por busca numérica no simplex de condutâncias); Klemm & Martens (2023, 2024) encontram saddle-node e transições não locais em motifs e redes vasculares, com calibração de γ. O fenômeno de dobra/colapso crítico em rede adaptativa **não é novo** — o que este trabalho agrega é a caracterização **exata** `E_c(G) = min_P min_I E_P(I)` com prova escrita (pendente de validação humana), o vínculo Betti↔estabilidade (Teorema 3) e o pacote fracionário (`Ω_c(α)` com limiar `α_min`). Nenhuma referência encontrada na rodada 1 combina esses três elementos; as limitações da busca (bases formais, revisão por pares) estão declaradas na §6 do documento de revisão.

**Referências chave:** Onsager (1931), Prigogine (1947), Glansdorff & Prigogine (1971), Odum & Pinkerton (1955), Odum (1996), Landauer (1961), Hu & Cai (2013), Lim (2020), Matignon (1996), Podlubny (1999), Klemm & Martens (2023, 2024), Dhanuka et al. (2025).

---

## 6. Conclusão e trabalhos futuros

Tomamos Onsager, Prigogine e Odum como três inspirações complementares de um único funcional F(g) e de uma única lei de adaptação — não como axiomas de uma unificação — e obtivemos resultados exatos de convergência, estabilidade espectral, identidade estacionária entre dissipação e custo (com a regra do meio como caso c = 0, γ = 2) e bifurcações. O trabalho fornece uma base matemática para prever o comportamento de redes adaptativas descentralizadas, com verificação numérica rigorosa.

Estado em 23/12/2026 e trabalhos restantes, na ordem do gargalo: (1) **validação humana da prova F2-1** (dobra em redes gerais, c = 0 e c > 0) pelo autor — roteiro em `docs/f2-1-roteiro-validacao-humana.md`; só depois ela entra como resultado citado; (2) monotonia global e positividade do fluxo fracionário não linear; (3) dinâmica não linear do modelo B perto de Ω_c; (4) ponte modelo↔Lean, derivando as hipóteses hoje explícitas do funcional/rede concretos; (5) validação experimental em hardware. F2-2, F2-3 (incl. Ω_c(α) fracionário), F2-4 (versão estocástica, Gibbs/Kramers) e as extensões §1.3 da F2-1 (γ_e/c_e heterogêneos, Neumann + γ ≥ 1, bacias de atração) estão fechados e incorporados acima (Proposição 6.1, Teorema 7, §4.2 e §1.4–§1.6 do doc de continuidade).

---

## Referências

1. Onsager, L. (1931). Reciprocal relations in irreversible processes I–II. Phys. Rev. 37, 405; 38, 2265.
2. Prigogine, I. (1947). Étude thermodynamique des phénomènes irréversibles. Dunod/Desoer.
3. Glansdorff, P.; Prigogine, I. (1971). Thermodynamic Theory of Structure, Stability and Fluctuations. Wiley.
4. Odum, H. T.; Pinkerton, R. C. (1955). Time's speed regulator. American Scientist 43, 331–343.
5. Odum, H. T. (1996). Environmental Accounting: Emergy and Environmental Decision Making. Wiley.
6. Landauer, R. (1961). Irreversibility and heat generation in the computing process. IBM J. Res. Dev. 5, 183–191.
7. Tero, A. et al. (2010). Rules for biologically inspired adaptive network design. Science 327, 439.
8. Bonifaci, V.; Mehlhorn, K.; Varma, G. (2012). Physarum can compute shortest paths. J. Theor. Biol. 309, 121.
9. Hu, D.; Cai, D. (2013). Adaptation and optimization of biological transport networks. Phys. Rev. Lett. 111, 138701.
10. Katifori, E.; Szöllősi, G.; Magnasco, M. (2010). Damage and fluctuations induce loops in optimal transport networks. Phys. Rev. Lett. 104, 048704.
11. Corson, F. (2010). Fluctuations and redundancy in optimal transport networks. Phys. Rev. Lett. 104, 048703.
12. Bohn, S.; Magnasco, M. (2007). Structure, scale, and function of adaptive networks. Phys. Rev. Lett. 98, 088702.
13. Lim, L.-H. (2020). Hodge Laplacians on graphs. SIAM Review 62, 685.
14. Martyushev, L.; Seleznev, V. (2006). Maximum entropy production principle in physics, chemistry and biology. Phys. Rep. 426, 1.
15. Matignon, D. (1996). Stability results for fractional differential equations. CESA'96.
16. Podlubny, I. (1999). Fractional Differential Equations. Academic Press.
17. Tang, T.; Yu, H.; Zhou, T. (2019). On energy dissipation theory and numerical stability for time-fractional phase-field equations. SIAM J. Sci. Comput.

---

## Anexo: arquivos reproduzíveis

- `codigo/otra_unified.py` — modelo, testes numéricos e figuras (Figs. 1–6).
- `docs/teoria-aberto-desenvolvimento-continuidade.md` — provas e estado de F2-1…F2-4.
- `lean_project/` — formalização Lean 4 (Teorema 2; Teorema 1 itens 1–4, condicional sob hipóteses explícitas).
- `results.json` — valores numéricos citados no texto.
