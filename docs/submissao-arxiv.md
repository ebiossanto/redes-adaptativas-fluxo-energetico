# Preparação da submissão — pré-print arXiv e periódico (F1-3)

> Estado: **preparado tecnicamente**; pendem ações que exigem conta/credenciais
> do autor (conta arXiv, endorsement, afiliação). Atualizado em 2026-11-29.

## 1. O que já está pronto (e verificado)

| Item | Estado | Evidência |
|---|---|---|
| Artigo em Markdown (fonte canônica) | ✅ | `papers/01-paper-principal/artigo-completo.md` |
| Artigo em LaTeX | ✅ | `papers/01-paper-principal/artigo-completo.tex` |
| PDF compilado (15 pp., 5 figuras) | ✅ | `papers/01-paper-principal/artigo-completo.pdf` (compilado 2× `pdflatex`, zero erros) |
| Figuras em PDF (formato arXiv) | ✅ | `figuras/fig1..fig5*.pdf` (geradas pelo script, sem data embutida) |
| Referências verificadas | ✅ | `referencias.bib` — 18 refs contra fontes primárias (2026-11-28) |
| Números do artigo conferidos | ✅ | `docs/relatorio-reproducao.md` + suíte pytest (9 testes) |
| Verificação independente | ✅ | CI verde: pytest + `lake build` + `axiom-audit` (sem `sorry`) |
| Documento de divulgação | ✅ | `docs/documento-linguagem-simples.md` |

## 2. Metadados sugeridos para o arXiv

- **Título:** Redes Adaptativas por Fluxo de Energia: um modelo de gradiente
  inspirado em Onsager, Prigogine e Odum, com teoremas de Lyapunov, índice de
  Morse de Hodge e bifurcações exatas
- **Autor:** Euzébio Soares dos Santos *(preencher afiliação e e-mail no
  formulário)*
- **Resumo:** usar o "Resumo" do artigo (§ Resumo do `.tex`).
- **Comentários (campo opcional):** `15 páginas, 5 figuras. Código e dados:
  https://github.com/ebiossanto/redes-adaptativas-fluxo-energetico`
- **Categorias sugeridas:**
  - primária: **nlin.AO** (Adaptive Systems) — ou `physics.comp-ph` se
    preferir ênfase computacional;
  - cruzadas: `q-bio.PO` (populações/ecologia de redes), `cond-mat.stat-mech`
    (processos irreversíveis), `physics.bio-ph`.
- **Licença:** padrão do arXiv (licença não-exclusiva de distribuição) ou CC BY
  4.0, à escolha do autor.

## 3. Pacote de fonte a enviar

Zip contendo (o arXiv compila no servidor):

```
artigo-completo.tex
figuras/fig1_lyapunov.pdf
figuras/fig2_pitchfork.pdf
figuras/fig3_chain.pdf
figuras/fig4_fold.pdf
figuras/fig5_fractional.pdf
```

O `.tex` usa só pacotes padrão (`amsmath`, `amssymb`, `amsthm`, `booktabs`,
`graphicx`, `hyperref`) e as referências estão embutidas (não há `.bib`/`.bbl`
a enviar). O pacote já foi gerado: **`papers/03-submissao/arxiv-source.zip`**
(6 arquivos: `.tex` + 5 figuras PDF). Para regenerar:

```powershell
cd papers/01-paper-principal
Compress-Archive -Path artigo-completo.tex, figuras/*.pdf -DestinationPath ..\03-submissao\arxiv-source.zip -Force
```

*(o zip não é versionado — é artefato de envio; ver `.gitignore`.)*

## 4. Passo a passo do envio (requer conta do autor)

1. **Conta:** criar conta em `arxiv.org` com e-mail institucional, se possível.
2. **Endorsement:** submissores novos precisam de *endorsement* para a
   categoria primária — peça a um pesquisador com histórico de submissões no
   arXiv (ou inicie o pedido de endorsement próprio no site). É a única etapa
   que depende de terceiro.
3. **New submission:** preencher metadados (§2), subir o zip (§3), conferir a
   **pré-visualização da compilação** no site (deve gerar as 15 páginas com as
   figuras).
4. **Submeter** antes da janela de anúncio da semana desejada; até a data de
   anúncio é possível enviar uma versão corrigida (*replace*).
5. **Depois do arXiv:** registrar o identificador (`arXiv:2611.xxxxx`) no
   README, `CITATION.cff` e no artigo.

## 5. Pendências antes do envio (ação humana)

- [ ] **Revisão final humana** do PDF de 15 páginas (o autor; a nota de método
      sobre apoio de IA deve ser mantida — é requisito de honestidade).
- [ ] **Afiliação + e-mail** para os metadados.
- [ ] **Endorsement** do arXiv (§4.2).
- [ ] Decidir periódico-alvo (§6) — opcional para o pré-print.
- [ ] **Versão em inglês** para periódico (§6) — trabalho substancial
      pendente; o arXiv aceita português, a maioria dos periódicos não.

## 6. Periódico-alvo (etapa seguinte do F1-3)

O pré-print pode sair antes da versão em inglês. Opções coerentes com o
conteúdo (classificar conforme a ênfase escolhida):

| Ênfase | Periódico |
|---|---|
| Sistemas complexos / redes | *Journal of Complex Networks*, *Entropy* (MDPI) |
| Física estatística / processos irreversíveis | *Physical Review E*, *Physica A* |
| Ecologia de sistemas / redes tróficas | *Ecological Modelling*, *Journal of Theoretical Biology* |
| Divulgação em PT | *Revista Brasileira de Ensino de Física* (versão didática) |

Requisito comum: **texto em inglês**, figuras em PDF (já prontas) e referências
no formato do periódico (hoje em lista manual — migrar para `.bib` na escolha
do periódico; `referencias.bib` já contém as 18 refs prontas).

## 7. Como regenerar o PDF localmente

```powershell
cd papers/01-paper-principal
pdflatex artigo-completo.tex   # 1ª passada
pdflatex artigo-completo.tex   # 2ª passada (referências cruzadas)
```

Qualquer TeX Live/MiKTeX/TinyTeX recente basta (o `.tex` foi validado com
TinyTeX v2026.11 / pdflatex em 2026-11-29).
