# F2-1 — Roteiro de validação humana da prova (c = 0)

**Para:** Euzébio, autor. **Objeto:** a prova em `docs/f2-1-dobra-redes-gerais.md` §3
(dobra em redes gerais, c = 0, γ ∈ (0,1), Thévenin, k_e heterogêneos).
**Estado em 18/12/2026:** prova escrita (por IA), revisão técnica item a item feita
em 12/12/2026, verificação numérica em `tests/test_fold_general.py` e
`tests/test_fold_network_theorem.py`. **Falta só a sua validação** — sem ela, o
resultado não entra citado como fechado no artigo. Este roteiro não valida nada
por você: ele organiza a leitura para você validar (ou refutar) com as próprias mãos.

**Objetivo declarado do trabalho (18/12/2026):** terminar e aprender, sem
publicação. Por isso a validação aqui é também estudo: ao fim, você deve conseguir
explicar a prova em 5 minutos sem olhar o texto.

---

## Como usar (3 sessões curtas)

| Sessão | Trecho | Tempo sugerido | Entrega sua |
|---|---|---|---|
| 1 | Setup, enunciado (§1–§2) e lei de aresta (§3.1) | 30–40 min | Responder Q1–Q4 por escrito |
| 2 | Limite inferior (§3.2) | 40–50 min | Responder Q5–Q9; desenhar um exemplo com ciclo |
| 3 | Exatidão e estabilidade (§3.3–§3.4) | 40–50 min | Responder Q10–Q15; refazer a conta do Hessiano num caso pequeno |

Regra: em cada passo, primeiro tente derivar sozinho; só depois compare com o texto.
Anote onde travar — travar num passo é dado, não falha: é onde a prova precisa de
mais explicação ou onde pode haver buraco.

---

## Sessão 1 — O que está sendo afirmado

Leia §1 e §2. Fixe: a = 1/(1+γ), b = (1−γ)/(1+γ) ∈ (0,1); K_P = Σ_{e∈P} k_e^{1/(1+γ)};
h(K) = I*(K)(1+b)/(b·g_s), I*(K) = (b·K·g_s)^{1/(1+b)}; a tese é E_c(G) = h(K_min).

- **Q1.** Por que γ < 1 é essencial? O que muda na lei ġ_e se γ ≥ 1 (pense no sinal
  do expoente γ−1 e no comportamento perto de g_e = 0)?
- **Q2.** Por que arestas com g_e = 0 são admissíveis num equilíbrio quando γ < 1?
  (Pista: ∂F/∂g_e em 0.) E por que, uma vez extinta, a aresta não volta?
- **Q3.** Confira o caso de um canal: com P de uma aresta, k_e = k, a fórmula
  E_c(G) = h(K_min) reproduz g_c = g_s(1−γ)/(1+γ) e
  E_c = 2√k/(1+γ) · g_c^{(γ−1)/2} do Teorema 4c do artigo? Faça a álgebra.
- **Q4 (§3.1).** Derive |Δφ_e| = k_e^a·|i_e|^{−b} a partir de Δφ_e² = k_e·g_e^{γ−1}
  e |i_e| = g_e|Δφ_e|. Por que Δφ_e ≠ 0 numa aresta ativa? Interprete o sinal
  negativo do expoente: o que é "resistência diferencial negativa" em palavras suas?

**Critério da sessão:** você explica, sem olhar, por que o problema é de caminho
mínimo e não de caminho mais curto em número de arestas (o exemplo `hetero_trap`
da §4: rota de 2 arestas com k = 4 perde para rota de 3 com k = 0,25).

## Sessão 2 — O limite inferior (§3.2), o coração da prova

É o passo que diz: nenhum equilíbrio não nulo existe abaixo de h(K_min).

- **Q5.** Por que I > 0 num equilíbrio não nulo? Reconstrua o argumento (I = 0 ⇒
  potenciais constantes por componente ⇒ Δφ_e = 0, contradição com Q4).
- **Q6.** Orientando cada aresta ativa do maior para o menor potencial, por que o
  grafo orientado é acíclico? O que aconteceria se duas arestas tivessem o mesmo
  potencial nas pontas — isso pode ocorrer numa aresta ativa?
- **Q7.** O passo mais delicado: "um fluxo acíclico de s a t com valor I decompõe-se
  em caminhos dirigidos s→t com pesos positivos somando I; logo existe caminho
  simples P com 0 < i_e ≤ I para toda e ∈ A". Verifique: (a) por que a decomposição
  existe (pense em seguir o fluxo a partir de s até t, subtrair o gargalo, repetir);
  (b) por que i_e ≤ I vale para **toda** aresta ativa, e não só as do caminho
  escolhido; (c) onde a aciclicidade é usada — o que quebraria com um ciclo dirigido?
- **Q8.** Confira o telescoping: φ_s − φ_t = Σ_{e∈P} k_e^a·i_e^{−b} ≥ I^{−b}·K_P.
  Qual desigualdade usa i_e ≤ I, e por que o sentido é esse (b > 0)?
- **Q9.** Minimize f(I) = I/g_s + K_min·I^{−b} em I > 0: derive I* e h(K_min).
  Confira que f → ∞ nos dois extremos e que o mínimo é único (convexidade?).

**Critério da sessão:** desenhe uma rede pequena com um ciclo, invente potenciais e
correntes que satisfaçam Kirchhoff, e aponte com o dedo onde cada passo Q5–Q9 entra.
Se algum passo não couber no desenho, anote — é candidato a buraco ou a explicação
faltante.

## Sessão 3 — Exatidão e estabilidade (§3.3)

- **Q10.** Num caminho P em série, por que a corrente é comum a todas as arestas e
  E(I) = I/g_s + K_P·I^{−b}? Para E > h(K_P), por que há exatamente dois ramos
  I₋ ≤ I* ≤ I₊? Qual deles você espera estável, e por quê (intuição antes da conta)?
- **Q11.** Confira que g_e = (I²/k_e)^a satisfaz Δφ_e² = k_e·g_e^{γ−1} com
  Δφ_e = I/g_e. Por que as arestas fora de P (g = 0) não estragam o equilíbrio?
- **Q12 (a conta do Hessiano).** Refaça devagar: F(g) = −J + Σ k_e g_e^γ/γ, com
  J = E²/(s + 1/g_s), s = Σ 1/g_e. Derive J′(s) = −I², J″(s) = 2I²/D,
  ∂s/∂g_e = −1/g_e², ∂²s/∂g_e² = 2/g_e³ e chegue a
  H = diag(d_e) − (2I²/D)·vvᵀ, d_e = (1+γ)k_e g_e^{γ−2}, v_e = g_e^{−2}.
  Onde entra I² = k_e·g_e^{γ+1}? (Confira essa identidade a partir de Q11.)
- **Q13.** Pelo lema do determinante (matrix determinant lemma / Sherman–Morrison),
  H ≻ 0 ⇔ 1 − (2I²/D)·Σ v_e²/d_e > 0. Confira Σ v_e²/d_e = s/((1+γ)I²) e a
  redução a s < (1+γ)/((1−γ)g_s), equivalente a I > I*. Por que o ramo I₋ tem
  **exatamente um** autovalor negativo, e não mais?
- **Q14.** Por que Hessiano positivo definido implica estabilidade assintótica aqui?
  Qual é o papel de F ser função de Lyapunov (Teorema 1, item 2 — condicional sob
  hipóteses explícitas) e da restrição às arestas ativas?
- **Q15.** Arestas extintas: com x_e = g_e^{1−γ}, confira ẋ_e = (1−γ)(x_e·Δφ_e² − k_e)
  e por que x_e pequeno ⇒ extinção em tempo finito. Onde se usa Δφ_e limitado perto
  do equilíbrio?

**Critério da sessão:** refaça Q12–Q13 num caso concreto de 2 arestas em série com
números (ex.: γ = 0,5, k = 1, g_s = 1) e confira o sinal dos autovalores nos dois
ramos à mão ou com uma conta curta sua.

---

## O que a validação NÃO cobre (para não validar além da conta)

- c > 0: prova escrita em `docs/teoria-aberto-desenvolvimento-continuidade.md` §1.2
  (fechada em 21/12/2026), mas esta sessão valida apenas c = 0.
- Extensões §1.4–§1.6 (γ_e distintos por aresta, c_e heterogêneos, modo Neumann,
  γ ≥ 1, bacias de atração): escritas e verificadas numericamente (chave `sec13`,
  23/12/2026) — fora do escopo desta validação.
- A verificação numérica (§4 do documento) sustenta, não substitui, a prova.

## Critério de aceite (sua decisão, registrada por você)

A validação está feita quando você puder, sem consultar o texto:

1. Enunciar o teorema e o papel de cada hipótese (c = 0, γ ∈ (0,1), Thévenin, k_e > 0).
2. Reproduzir os três movimentos da prova: lei de aresta → limite inferior por
   caminho → exatidão + Hessiano.
3. Apontar o passo mais delicado (Q7) e explicar por que ele vale.
4. Dizer o que o teorema não afirma (lista acima).

Ao concluir, registre data e veredito no topo de `docs/f2-1-dobra-redes-gerais.md`
e avise a Valéria: aí atualizamos artigo, README e roadmap de "aguarda validação
humana" para "validado pelo autor em <data>". Se encontrar um buraco, registre onde
— corrigir a prova também é terminar o trabalho.
