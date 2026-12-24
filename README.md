# OTRA – Redes Adaptativas por Fluxo de Energia

## Visão geral

**OTRA** (**O**perador **T**ermodinâmico de **R**edes **A**daptativas — nome adotado em `anexos/rascunho-inicial.md`) é um pacote Python de reprodução numérica do OTRA-γ, um modelo de gradiente inspirado em Onsager‑Prigogine‑Odum para redes de fluxo de energia. O projeto combina:

* **Modelagem em Lean 4** – uma prova de conceito formal (`lean_project/`): o Teorema 2 corrigido (identidade estacionária dissipação–custo e a "regra do meio" no caso c = 0, γ = 2) em `Otra.lean`, núcleo puro sem Mathlib, e os **quatro itens** do Teorema 1 (invariância do ortante, identidade de Lyapunov/monotonia de F, convexidade estrita de F, coercividade/minimizador/convergência) em `Otra/Lyapunov.lean`, `Otra/Theorem1.lean` e `Otra/Convergence.lean` com Mathlib — todos sem `sorry`, com auditoria de axiomas na CI — formalização **condicional sob hipóteses explícitas** (concavidade de J, coercividade de F, existência de solução global e afastamento da fronteira assumidos; ver tabela da fronteira modelo↔Lean abaixo).
* **Implementação numérica em Python** – o módulo `codigo/otra_unified.py` resolve as equações diferenciais ordinárias (via `scipy.integrate.solve_ivp`), calcula o minimizador do funcional (`L‑BFGS‑B`), e inclui seis grupos de testes (Teoremas A‑F) que verificam propriedades de estabilidade, pitchfork, transcítica, dobra e memória fracionária, entre outros.
* **Suite de testes pytest** – vinte e quatro testes (funções) em quatorze arquivos (`test_fold_network_theorem.py`, `test_fold_general.py`, `test_fold_cost.py`, `test_theorem_A.py`, `test_theorem_B.py`, `test_theorem_C.py`, `test_theorem_2.py`, `test_pitchfork.py`, `test_chain_transcritical.py`, `test_fold.py`, `test_fractional.py`, `test_casimir_hopf.py`, `test_stochastic_branch.py`, `test_sec13.py`) que validam a geração do ficheiro `results.json` e os resultados esperados (ver `docs/relatorio-reproducao.md` para a comparação com a tabela do artigo).
* **Estado e destino (23/12/2026)** – F2-2 (monotonia local de F no fluxo fracionário, Prop. 6.1 do artigo), F2-3 (Casimir/Hopf, Teorema 7) e F2-4 (Gibbs/Kramers, §4.2) fechados e incorporados ao artigo; F2-1 (dobra em redes gerais, c = 0) aguarda validação humana do autor. Por decisão do autor, o trabalho **não será publicado** (sem arXiv, periódico, Zenodo ou PyPI como meta): o objetivo é terminá-lo e aprender com ele. O histórico de preparativos de publicação permanece nos documentos como registro.

### Fronteira modelo↔Lean

Definições: *gₑ* = condutância da aresta *e*; *F(g)* = funcional OTRA, *F(g) = −J(g) + c·Σgₑ + (k/γ)·Σgₑ^γ*; *J* = termo de fonte (depende do modo Neumann/Dirichlet/Thévenin); *γ* = expoente de custo; *c, k* = parâmetros de custo; *τ* = escala de tempo; *Δφₑ* = diferença de potencial na aresta *e*.

| Hipótese / peça | Onde é assumida no Lean | Derivada do modelo concreto? | O que falta para derivar |
|---|---|---|---|
| Identidade de Lyapunov dF/dt = −(1/τ)Σ gₑ(∂ₑF)² | `Otra/Lyapunov.lean` — provada, sem hipótese sobre F | Sim, como identidade algébrica do campo gradiente | Nada; é a peça fechada |
| Invariância do ortante (gₑ > 0 preservado) | `Otra/Theorem1.lean` item (1) — provada para campo ġₑ = gₑ·hₑ(g) com h contínuo | Parcial: forma do campo é a do modelo, mas a **existência de solução global é assumida** | Existência global da EDO no ortante, por modo de fonte |
| Convexidade estrita de F | `Otra/Theorem1.lean` item (3) — provada **sob** `ConcaveOn ℝ (Ici 0) J`, γ > 1, k > 0 | Não: concavidade de J é hipótese explícita | Provar J côncava a partir do Laplaciano/potenciais, por modo (sugestão: Dirichlet primeiro, a mais tratável) |
| Coercividade de F, minimizador, convergência | `Otra/Convergence.lean` item (4) — provado sob S invariante e pré-compacto, minimizador interior, F diferenciável com gradiente contínuo, afastamento uniforme da fronteira (∃ δ > 0) | Não: `Coercive F` e δ > 0 são hipóteses abstratas | Coercividade do F concreto por modo; δ > 0 é onde γ < 1 (extinção em tempo finito) e arestas podadas moram |
| Ponte ∂F/∂gₑ = −((Δφₑ)² − c − k·gₑ^(γ−1)) | Não aparece: no Lean, `dF` é função abstrata e `ι` é um tipo finito qualquer, sem grafo nem Laplaciano | Não | Formalizar a rede (grafo, Laplaciano, potenciais) e derivar o gradiente — é a fronteira entre "esqueleto formalizado" e "OTRA formalizado" |

Leitura honesta da tabela: 1 peça fechada sem hipótese, 1 parcial, 3 condicionais. A frase correta é **"Teorema 1 formalizado 4/4 em Lean, condicional sob hipóteses explícitas"**.

## O que o projeto faz

1. **Simulação dinâmica** – integra a lei de adaptação  
   \[
   \tau\,\frac{dg_e}{dt}=g_e\bigl(d\phi_e^2 - c - k\,g_e^{\gamma-1}\bigr)
   \]
   para diferentes modos de fonte (Neumann, Dirichlet, Thevenin) e expoentes de custo \(\gamma\).

2. **Análise de teoremas** – verifica teoremas de Lyapunov, convexidade, espectro do Hessiano, bifurcações pitchfork, transcítica, dobra e memória fracionária (Caputo).

3. **Geração de figuras e dados** – produz fichas PNG/SVG (ex.: `fig1_lyapunov.png`) e um ficheiro `results.json` com métricas consolidadas (erros, minimizadores, espectros, etc.).

4. **Pacote Python local** – o `pyproject.toml` define o nome `otra`, versão `0.1.0`, dependências (`numpy`, `scipy`, `matplotlib`, `mpmath`) e um entry‑point de linha de comando `otra = "codigo.otra_unified:main"`, para instalação local/editável. Não há meta de publicação no PyPI (decisão de 18/12/2026).

## Para que serve

* **Pesquisa em redes complexas** – testes de hipóteses sobre estabilidade, convexidade e bifurcações em sistemas de fluxo de energia.
* **Educação** – material didático para cursos de modelação matemática, teoria de controle e redes complexas.
* **Protótipo de software** – base para desenvolvimentos comerciais ou acadêmicos que necessitem de simulação de redes adaptativas com parâmetros de custo variáveis.

## Sugestões de aplicação

Sugestões exploratórias, sem validação no modelo atual; o destino declarado do trabalho (18/12/2026) é terminar e aprender, sem publicação.

| Área | Como usar o OTRA |
|------|------------------|
| **Modelação de redes elétricas de micro‑geração** | Ajustar parâmetros `k`, `γ`, `c` para representar custos de manutenção de cada aresta e estudar a estabilidade da rede sob diferentes fontes (Thevenin, Neumann, Dirichlet). |
| **Estudos de eficiência energética** | Usar a funcional `F(g)` como índice de “custo total” e executar o minimizador `L‑BFGS‑B` para encontrar a configuração de condutâncias que minimiza o custo global. |
| **Pós‑graduação / cursos** | Os testes `test_theorem_*` já vêm com scripts e figuras; basta rodar `python -m pytest tests/` para obter resultados imediatos. |
| **Prototipagem de controladores adaptativos** | O script `codigo/otra_unified.py` aceita parâmetros via linha de comando (`python codigo/otra_unified.py A B fold`), permitindo integração em pipelines de otimização. |
| **Integração com frameworks de Machine Learning** | Os dados gerados (`results.json`, figuras) podem ser importados em notebooks Python para análise de séries temporais ou treinamento de modelos preditivos. |

## Leitura direta (índice externo)

Os arquivos internos do repositório (artigo em PDF, código-fonte individual,
provas formais e documentação) estão indexados para leitura direta, sem navegar
pelas pastas:

* **Índice completo:** <https://ebiossanto.github.io/redes-adaptativas-fluxo-energetico/> (GitHub Pages — página `index.html` deste repositório)
* **PDF do artigo (leitura direta):** <https://raw.githubusercontent.com/ebiossanto/redes-adaptativas-fluxo-energetico/master/papers/01-paper-principal/artigo-completo.pdf>
* **Código-fonte principal:** [`codigo/otra_unified.py`](https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico/blob/master/codigo/otra_unified.py)
* **Provas formais Lean:** [`lean_project/Otra.lean`](https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico/blob/master/lean_project/Otra.lean) · [`lean_project/Otra/Lyapunov.lean`](https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico/blob/master/lean_project/Otra/Lyapunov.lean) · [`lean_project/Otra/Theorem1.lean`](https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico/blob/master/lean_project/Otra/Theorem1.lean) · [`lean_project/Otra/Convergence.lean`](https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico/blob/master/lean_project/Otra/Convergence.lean)

## Tabela de evidências (diretriz do projeto)

Cada afirmação deste README é cruzada abaixo com o arquivo que a comprova —
conforme a diretriz global do projeto (rigor metodológico; sem promessas
exageradas). "Status" reflete a última verificação documental (2026-12-18); o CI do HEAD `61f5837` não foi confirmado nesta revisão (ver linha 1):

| # | Afirmação no README | Evidência (arquivo) | Como verificar | Status |
|---|---|---|---|---|
| 1 | 24 testes em 14 arquivos validam `results.json` e os resultados esperados | `tests/test_theorem_A/B/C.py`, `test_theorem_2.py`, `test_pitchfork.py`, `test_chain_transcritical.py`, `test_fold.py`, `test_fractional.py`, `test_fold_general.py`, `test_fold_network_theorem.py`, `test_fold_cost.py`, `test_casimir_hopf.py`, `test_stochastic_branch.py`, `test_sec13.py` | `python -m pytest tests/` → `24 passed` (baseline 15 passed / 64 s em 15/12/2026; `test_fold_cost.py` em 21/12/2026; `test_stochastic_branch.py` em 23/12/2026; `test_matignon_fractional_hopf` em 23/12/2026; `test_sec13.py` em 23/12/2026). Os testes gravam em diretório temporário (`OTRA_OUTDIR`) e **não** alteram `results.json` nem as figuras versionadas (verificado: `git status` limpo após a suíte) | ✅ local (23/12/2026) + CI (job "Suite pytest") |
| 2 | Teorema 2 formalizado em Lean **sem `sorry`** (núcleo puro, sem Mathlib) | `lean_project/Otra.lean` | `lake build` + CI `axiom-audit` (raiz `Otra`, 6 decls auditadas) | ✅ CI run `46214503992` |
| 3 | Itens (1), (2), (3) e (4) do Teorema 1 formalizados **sem `sorry`** (identidade de Lyapunov, monotonia e decaimento estrito; invariância do ortante positivo; convexidade estrita de `F`; coercividade, existência/unicidade do minimizador e convergência) | `lean_project/Otra/Lyapunov.lean`, `lean_project/Otra/Theorem1.lean`, `lean_project/Otra/Convergence.lean` | CI `axiom-audit` (raízes `Otra.Lyapunov`, `Otra.Theorem1` e `Otra.Convergence`) | ✅ CI run `46214503992` (item 2) + `49024479720` (itens 1 e 3) + `49427543843` (item 4) |
| 4 | Lyapunov / convergência condicional (Teorema 1) verificado numericamente | `tests/test_theorem_A.py` | asserção de valor: `max_dF_dt_positive == 0.0` (monotonia de `F`) em `codigo/results.json` | ✅ |
| 5 | Espectro do Hessiano / decomposição de Hodge–Morse (Teorema 3) | `tests/test_theorem_B.py` | o teste valida presença/numericidade de `eig_min` (não-NaN); a **comparação com os valores teóricos** γ−1, γ+1 está em `docs/relatorio-reproducao.md` §Teorema 3 (erro 2,9e−9) | ✅ (estrutura) + ✅ (valores, Fase 0) |
| 6 | Pontos críticos exatos (Teorema 4): dobra `E_c` (4c) e transcítica `V_c` (4d) | `tests/test_theorem_C.py` + `otra_unified.py::test_theorem_C` (grupo enriquecido) | asserções de valor: `E_c` numérico (fsolve de `F′ = F″ = 0`) vs fórmula fechada (< 1e−6) e vs `1,7548` do artigo (< 1e−4); transcítica com poda abaixo de `V_c` (< 1e−6) e ramo teórico acima (< 1e−4) | ✅ |
| 7 | Teorema 2 — caso especial `c=0`, `γ=2` ("regra do meio") + identidade de envelope por modo de fonte | `tests/test_theorem_2.py::test_theorem_2_c0_g2` | asserções de valor: `abs_err < 1e-6`, `grad_inf < 1e-6`, `envelope_err < 1e-6` nos 3 modos | ✅ |
| 8 | Teorema 2 — identidade geral `D = γ·C_γ + (1−γ)·c·Σg` | `tests/test_theorem_2.py::test_theorem_2_general_identity` | asserções de valor: `resid_general < 1e-6`, `abs_D_minus_2C > 1e-3`, equilíbrios podado/interior presentes | ✅ |
| 9 | Bifurcação pitchfork (`γ=1`, dois canais paralelos) | `tests/test_pitchfork.py` | o teste valida a geração da curva de assimetria (21 pontos); o **limiar γ_c = 1** é comparado em `docs/relatorio-reproducao.md` §4(a) | ✅ (estrutura) + ✅ (valores, Fase 0) |
| 10 | Transcrítica exata numa cadeia (Dirichlet + custo linear `c`) | `tests/test_chain_transcritical.py` | o teste valida as métricas por `N`; o **erro do limiar `V_c = N√c`** é comparado em `docs/relatorio-reproducao.md` §4(d) | ✅ (estrutura) + ✅ (valores, Fase 0) |
| 11 | Dobra (saddle-node) para `γ<1` com fonte de Thévenin | `tests/test_fold.py` | o teste valida `g_c`/`E_c` presentes e numéricos; **`E_c = 1,7548`** é comparado em `docs/relatorio-reproducao.md` §4(c) | ✅ (estrutura) + ✅ (valores, Fase 0) |
| 11b | Dobra em redes gerais (F2-1): E_c(G) = h(K_min), caminho mínimo (Dijkstra, pesos k_e^(1/(1+γ))), c = 0, γ < 1, Thévenin; inclui k_e heterogêneos | `docs/f2-1-dobra-redes-gerais.md` (prova §3), `tests/test_fold_general.py`, `tests/test_fold_network_theorem.py` | `python -m pytest tests/test_fold_general.py tests/test_fold_network_theorem.py` (grafos homogêneos, armadilha heterogênea e 4 grafos aleatórios; Hessiano nos dois ramos: 1 autovalor < 0 no ramo instável) | ✅ numérico; ✅ revisão técnica da prova item a item em 12/12/2026 (lei de aresta, limite inferior, existência, conta do Hessiano e critério I > I\* conferidos analiticamente); ⚠️ **pendente validação humana antes de entrar no artigo** |
| 12 | Memória fracionária de Caputo (relaxação em lei de potência) | `tests/test_fractional.py` | o teste valida `F_monotone` e `late_slope` por `α`; as **inclinações log-log** são comparadas em `docs/relatorio-reproducao.md` §Prop. 6 | ✅ (estrutura) + ✅ (valores, Fase 0) |
| 12b | Monotonia local de F no fluxo fracionário (F2-2, Prop. 6.1): energia modal não crescente, assíntota `t^(−2α)` | `docs/teoria-aberto-desenvolvimento-continuidade.md` §2.2 (prova), bloco `prop22` da chave `frac`, `tests/test_fractional.py` | lemma de ortogonalidade 4,0e−16; inclinações −1,841/−1,435/−0,993 vs `−2α` | ✅ fechado (18/12/2026); monotonia global e positividade abertas |
| 12c | Casimir/Hopf (F2-3, Teorema 7): modelo A estável ∀ m, Ω; modelo B com Hopf exato `Ω_c = tr(DH)/tr(JDH)` | `docs/teoria-aberto-desenvolvimento-continuidade.md` §3, `tests/test_casimir_hopf.py`, fig6 | `Ω_c` = 6,000 (k=[1,2]) e 3,333 (k=[1,4]); sem Hopf no caso simétrico | ✅ fechado (15/12/2026) + Ω_c(α) fracionário (23/12/2026); não linear aberto |
| 13 | `results.json` com métricas consolidadas, comparadas linha a linha ao artigo | `codigo/results.json` (rastreado) | `docs/relatorio-reproducao.md` (Fase 0) | ✅ |
| 14 | Figuras PNG/SVG/PDF geradas pelo script | `papers/01-paper-principal/figuras/fig1..fig6.*` | re-execução da suíte regenera as 6 figuras | ✅ |
| 15 | Referências bibliográficas verificadas contra fontes primárias | `referencias.bib` (18 refs) | `docs/relatorio-reproducao.md` + histórico Fase 0 | ✅ |
| 15b | Bloco Verilog `resilient_r_star_block` (RPU: dispara quando R\* ≤ 1) sem *wrap-around* da soma de dano (bug corrigido em 2026-12-12: a comparação usava a soma truncada a 16 bits) | `hardware/resilient_r_star_block.v`, `hardware/resilient_r_star_selfcheck_tb.v` | `iverilog -g2012 -o sc hardware/resilient_r_star_selfcheck_tb.v hardware/resilient_r_star_block.v && vvp sc` → `SELFCHECK PASS (5007 vetores)`; o bloco anterior falha na mesma suíte (**4130 erros** com Verilator 5.54; o número exato depende do gerador `$random` de cada simulador) | ✅ local (Verilator 5.54, 12/12/2026) + CI (job "Simulação Verilog", **novo — executa no push**) |
| 15c | RPU sintetizada para iCE40UP5K: 126 LC e Fmax ≈ 35 MHz com Yosys 0.33/nextpnr 0.6 (com Yosys 0.71: 101 LC e 41 MHz — contagem depende da versão), netlist pós-síntese idêntica a um modelo dourado em Python | `hardware/fpga/`, `docs/fpga-sintese-rpu.md` | `make -C hardware/fpga check` | ✅ re-verificado em 12/12/2026 (RTL×dourado e pós-síntese×dourado PASS; bitstream 104 090 bytes; 12 MHz PASS) + CI (job "Síntese FPGA", **novo — executa no push**); ✅ pinagem conferida com o PCF público da iCEBreaker (CLK 35, LEDR_N 11, LEDG_N 37); ⚠️ **não testado em placa** |
| 16 | Pacote pip `otra` 0.1.0 com entry-point `otra` | `pyproject.toml` + função `main()` em `codigo/otra_unified.py` | `python -c "from codigo.otra_unified import main"` (importa OK) e `python -m build` gera `dist/` | ✅ import/build local OK; publicação no PyPI **fora de escopo** por decisão do autor (18/12/2026) |
| 17 | Artigo consolidado de aprendizagem/conclusão (`.md` + `.tex` + PDF), com F2-2/F2-3 incorporados | `papers/01-paper-principal/artigo-completo.{md,tex,pdf}` | `pdflatex artigo-completo.tex` ×2 | ✅ texto atualizado (18/12/2026); **não será submetido** (decisão do autor — sem arXiv/periódico); `docs/submissao-arxiv.md` fica como registro histórico |

## Documentos-chave

* `docs/relatorio-reproducao.md` — comparação linha a linha entre a tabela de verificação do artigo e o `results.json` (Fase 0).
* `referencias.bib` — referências bibliográficas verificadas contra fontes primárias (Fase 0).
* `docs/roadmap-desenvolvimento.md` — plano em fases (F0–F4).
* `docs/analise-trabalho.md` — análise do corpo de trabalho (contribuições, limitações, itens abertos).
* `docs/teoria-aberto-desenvolvimento-continuidade.md` — provas e estado de F2-1…F2-4 (F2-2, F2-3 e F2-4 fechados; F2-1 aguarda validação humana).
* `docs/f2-1-roteiro-validacao-humana.md` — roteiro passo a passo para o autor validar a prova F2-1 (gargalo atual).

* `docs/revisao-bibliografica-formal.md` — revisão bibliográfica formal (prior art, originalidade, enquadramento "três inspirações"; rodada 1 concluída, pendências na §6).
* `docs/submissao-arxiv.md` — registro histórico do preparativo de submissão (F1-3); fora de escopo desde 18/12/2026.
* `docs/documento-linguagem-simples.md` — divulgação em linguagem simples (F1-4).
* `CITATION.cff` / `CITATION.bib` — como citar este trabalho.
* `CONTINUITY.md` — roteiro operacional (Lean, pacote local, pytest).

## Como começar

```powershell
# 1. Clonar o repositório
git clone https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico.git
cd redes-adaptativas-fluxo-energetico

# 2. Criar um ambiente virtual (recomendado)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Instalar dependências (pacote + extra de testes; não há requirements.txt)
pip install -e ".[test]"

# 3. (Opcional) Build local do pacote (sem publicação — decisão de 18/12/2026)
python -m build                     # gera dist/otra-0.1.0.tar.gz e .whl, só para uso local

# 4. Rodar os testes pytest
python -m pytest tests/            # deve mostrar 24 passed (Teoremas 1-3 — incl. caso c=0 γ=2 e identidade geral do Teorema 2 —, pitchfork, transcítica, dobra c=0 e c>0, fracionário, Casimir/Hopf F2-3 + Matignon Ω_c(α), estocástico F2-4, §1.3 heterogêneos/Neumann/bacias)

# 5. Simular um cenário simples
python codigo/otra_unified.py A     # Teorema A (Lyapunov / convergência condicional)

# 6. (Opcional) escolher onde gravar results.json e figuras
$env:OTRA_OUTDIR = "saida"          # PowerShell; no bash: export OTRA_OUTDIR=saida
python codigo/otra_unified.py fold  # grava em saida/results.json e saida/figuras/
# Fora de um clone do repositório (pip install não editável) a saída vai para ./otra_output

# 7. (Opcional) simulação do bloco Verilog (requer Icarus Verilog)
iverilog -g2012 -o sc hardware/resilient_r_star_selfcheck_tb.v hardware/resilient_r_star_block.v
vvp sc                              # SELFCHECK PASS
```

## Licença

Este projeto está licenciado sob a **MIT License** – veja o ficheiro `LICENSE` para mais detalhes.

---
*Projeto desenvolvido por Euzebio, 2026. Contribuições e issues são bem-vindos no GitHub.*