# OTRA — fator 2 do P_diss esclarecido (10/12/2026)

> **Nota de arquivamento:** este documento foi arquivado no repositório em 10/12/2026. A explicação abaixo foi **confirmada por re-execução** na mesma data: Teorema A Neumann P_diss = 0,9141781136; Teorema 2 Neumann P_diss = 1,8287756062; razão medida = **2,0004587** (ver `docs/relatorio-fechamento-otra-2026-12-10.md`, Adendo §12). A linha de esclarecimento foi acrescentada a `docs/relatorio-reproducao.md` (§3.11).

**Pergunta aberta que ficou no relatório de fechamento do OTRA (§2):** por que `theorem_2.neumann.P_diss` = 1,8288 e `theorem_A.neumann.P_diss` = 0,9142 no `results.json` — um fator 2?

**Resposta, por leitura do código (`codigo/otra_unified.py`, clone HEAD `a5c3352`): não é erro nem fator sistemático. É a mesma quantidade medida em duas redes diferentes.**

## A mesma fórmula nos dois casos

Nos dois testes, `P_diss` é calculado com a mesma expressão:

`P = Σ g · (Δφ)²`, no minimizador `g` da rede.

- Teorema A (`test_theorem_A`, linha ~268): `P = float(np.sum(gst * dph ** 2))`
- Teorema 2 (`test_theorem_2_c0_g2`, linha ~305): `P = float(np.sum(g * net.dphi(g) ** 2))`

## Redes diferentes

| | Teorema A | Teorema 2 (c=0, γ=2) |
|---|---|---|
| Rede | n=7, m=12, grafo aleatório `rand_graph(n, m, 3)` | n=5, m=7, arestas fixas `[(0,1),(1,2),(2,3),(3,4),(0,2),(1,3),(2,4)]` |
| Modo Neumann | I=1,0 | I=1,0 |
| k, γ | k=1, γ=2 | k=1, γ=2, c=0 |

Ou seja: mesmos parâmetros físicos, **redes diferentes** — por isso os valores de P_diss diferem. Não há nada a corrigir no código.

## O "fator 2" não é exato — e não se repete nos outros modos

Valores lidos de `codigo/results.json`:

| Modo | Teorema A | Teorema 2 | Razão |
|---|---|---|---|
| Neumann | 0,9141781152395959 | 1,8287756062323557 | **2,00046** |
| Dirichlet | 1,3089032281546515 | 0,16350037105507564 | 0,12491 |
| Thévenin | 0,3871970277829272 | 0,12415770260658149 | 0,32066 |

Se houvesse um fator 2 sistemático (soma sobre arestas orientadas vs. não orientadas, por exemplo), ele apareceria nos três modos. Só aparece — e aproximadamente — em Neumann, com desvio de 0,00042 em valor absoluto (razão 2,00046, não 2,00000). É coincidência numérica nesse modo, não uma definição diferente.

## Linha pronta para o relatório de reprodução

Para fechar o item E do patch de documentação, basta acrescentar uma linha em `docs/relatorio-reproducao.md` (ou no artigo, §4), com este texto:

> `P_diss` é a mesma quantidade, `Σ g·(Δφ)²`, nos dois testes; os valores diferem porque as redes diferem — Teorema A usa n=7, m=12 (grafo aleatório, semente 3) e Teorema 2 usa n=5, m=7 (arestas fixas). A razão próxima de 2 em Neumann (2,00046) é coincidência; em Dirichlet (0,125) e Thévenin (0,321) não há fator 2.

## O que isso muda no fechamento do OTRA

- A pergunta aberta do §2 do relatório de fechamento está **resolvida e confirmada por re-execução em 10/12/2026** (razão medida 2,0004587): não é erro, não exige mudança no código nem no artigo — só a linha de esclarecimento, já acrescentada a `docs/relatorio-reproducao.md` (§3.11).
- Os números do fechamento foram **re-medidos em 10/12/2026** (testes 9/9, reprodução 11/11, `lake build` concluído) — ver `docs/relatorio-fechamento-otra-2026-12-10.md`, Adendo §12.
- O patch de documentação (§5 do relatório) foi aplicado neste commit; o item E agora tem texto pronto, acima.
