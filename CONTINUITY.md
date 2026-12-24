# Documento de Continuidade – OTRA – Redes Adaptativas por Fluxo de Energia

Este documento descreve os próximos passos recomendados para o desenvolvimento, manutenção e expansão do projeto **OTRA**. Ele organiza o trabalho em três áreas principais: **Lean (compilação formal)**, **Pacote Python local** e **Suite pytest (expansão de testes)**.

> **Decisão do autor (18/12/2026):** o trabalho **não será publicado** — sem arXiv, periódico, Zenodo ou PyPI como meta. O objetivo é terminá-lo e aprender com ele. As seções e marcos de publicação abaixo ficam como **registro histórico** do preparativo, não como pendências. Prioridades atuais: validação humana do F2-1 (c = 0 e c > 0; roteiro em `docs/f2-1-roteiro-validacao-humana.md`), dinâmica não linear perto de Ω_c e ponte modelo↔Lean. F2-2, F2-3 (incl. fracionário Ω_c(α), 23/12/2026), F2-4 (Gibbs/Kramers, fechado em 23/12/2026) e as extensões §1.3 da F2-1 (γ_e/c_e heterogêneos, Neumann + γ ≥ 1, bacias de atração — fechadas em 23/12/2026, chave `sec13`) estão fechadas e incorporadas ao artigo.

> **Teoria em aberto (F2-1…F2-4):** o desenvolvimento e o plano de continuidade das
> extensões teóricas (dobra com c > 0, fluxo fracionário, acoplamento de Casimir/Hopf,
> versão estocástica) estão em
> [`docs/teoria-aberto-desenvolvimento-continuidade.md`](docs/teoria-aberto-desenvolvimento-continuidade.md).

> **Revisão bibliográfica formal (2026-12-24):** iniciada em
> [`docs/revisao-bibliografica-formal.md`](docs/revisao-bibliografica-formal.md)
> (rodada 1: 8 frentes; pendências de bases formais e revisão por pares na §6 do
> documento). Em paralelo, todo o repositório foi reenquadrado: o OTRA-γ é um
> **modelo de gradiente com três inspirações (Onsager, Prigogine, Odum)** — sem
> "unificação" — e "teorema" ficou reservado aos resultados de fato provados
> (Teoremas 1–4 e 7; a extensão heterogênea do §1.4 do doc de teoria foi
> rebaixada a **Proposição** por pendência de validação humana).

---

## 1. Compilar o Lean (verificação formal)

### 1.1. Estado atual (2026-11-29)
- **Toolchain** `leanprover/lean4:v4.36.0-rc2` via ELAN (pinned em `lean_project/lean-toolchain`).
- **`lean_project/Otra.lean`**: prova de conceito em **núcleo puro (sem Mathlib)** do Teorema 2 corrigido (identidade estacionária dissipação–custo e a "regra do meio" no caso c = 0, γ = 2), sem `sorry`.
- **`lean_project/Otra/Lyapunov.lean`**: com **Mathlib `v4.36.0-rc2` habilitado** (mesma tag do `lean-toolchain`), formaliza o item (2) do Teorema 1 — identidade de Lyapunov, monotonia `dF/dt ≤ 0` e decaimento estrito — sem `sorry`.
- **`lean_project/Otra/Theorem1.lean`**: formaliza os itens (1) e (3) do Teorema 1 com Mathlib — invariância do ortante positivo (`pos_solution_scalar_ode`, `orthant_invariant`) e convexidade estrita de `F` (`strictConvexOn_F`, com `ConcaveOn J` explícita) — sem `sorry`.
- **`lean_project/Otra/Convergence.lean`**: formaliza o item (4) do Teorema 1 com Mathlib — coercividade (`Coercive`, subníveis pré-compactos), existência (`exists_isMinOn_of_compact`) e unicidade (`unique_minOn_of_strictConvexOn`) do minimizador, condição de primeira ordem (`firstOrder_convexOn`) e convergência (`tendsto_atTop_of_dissipation`) — sem `sorry`.
- **`lakefile.toml`**: duas bibliotecas (`Otra` núcleo puro; `OtraMathlib` raiz dos módulos com Mathlib), `defaultTargets` compila as duas. Os esqueletos antigos (`_entry.lean`, `Math.lean`, `Math/Basic.lean`, `leanproject.toml`) estão em `lean_project/_arquivo/`.
- **Cache do Mathlib**: `lake exe cache get` baixa os oleans pré-compilados (~9000 arquivos; a CI do `lean-action` faz isso automaticamente).

### 1.2. Como compilar e executar

```powershell
Set-Location "D:\Redes adaptativas\repositorio-github\redes-adaptativas-fluxo-energetico\lean_project"
lake exe cache get  # 1ª vez apenas: baixa o cache do Mathlib
lake build          # verifica os teoremas das duas bibliotecas → "Build completed successfully"
lake exe otra       # imprime a verificação numérica concreta (D = k·Σg² = 3)
```

### 1.3. Restantes do Teorema 1 (Mathlib já habilitado)

O Teorema 1 (convexidade de `F` e convergência ao minimizador) é **condicional** na revisão atual. Status:

1. **Item 1** — invariantância do ortante positivo — **FECHADO** (`lean_project/Otra/Theorem1.lean`: `pos_solution_scalar_ode` + `orthant_invariant`; prova via fator integrante `u(t)=f(t)·exp(−∫₀ᵗH)` e FTC do Mathlib).
2. **Item 3** — convexidade estrita de `F` — **FECHADO** (`strictConvexOn_powerTerm`, `strictConvexOn_sum_rpow`, `strictConvexOn_pos_smul`, `strictConvexOn_F`; usa `strictConvexOn_rpow`/`convexOn_rpow` + hipótese explícita de concavidade de `J`).
3. **Item 4** — coercividade, existência/unicidade do minimizador e convergência — **FECHADO** (`lean_project/Otra/Convergence.lean`: `Coercive` + `isBounded_sublevel_of_coercive`/`isCompact_sublevel_of_coercive` (Heine–Borel), `exists_isMinOn_of_compact`, `unique_minOn_of_strictConvexOn`, `firstOrder_convexOn` e `tendsto_atTop_of_dissipation`; rota B sem sequências — cluster points + bolas disjuntas; auditoria de axiomas na CI como 4º passo `axiom-audit-root: Otra.Convergence`).

As hipóteses condicionais obrigatórias (§2.6 de `papers/02-provas-formais/provas.md`) devem aparecer como hipóteses explícitas nos enunciados formais — é o caso de `ConcaveOn ℝ (Ici 0) J` em `strictConvexOn_F`.

### 1.4. Rotina de manutenção
- Ao atualizar o Lean (`elan self update`), confira se `lean-toolchain` permanece consistente com a toolchain instalada.
- `lake build` deve completar sem `sorry`/`axiom`/`admit` (a prova do Teorema 2 é fechada).
- A suíte de CI (`leanprover/lean-action@v1`) compila o projeto automaticamente.

---

## 2. Pacote Python local (publicação fora de escopo desde 18/12/2026 — histórico)

### 2.1. Estado atual
- `python -m build` já foi executado e gerou:
  - `dist/otra-0.1.0.tar.gz`
  - `dist/otra-0.1.0‑py3‑none‑any.whl`

> **Nota (2026-12-10):** `dist/` é um artefato local **não versionado** (gerado na máquina do autor em 29/11/2026; ver `.gitignore`). O build é reproduzível a partir do repositório com `python -m build` — regenere `dist/` antes de qualquer upload ao PyPI.
- O `pyproject.toml` está configurado com nome `otra`, versão `0.1.0`, dependências (`numpy`, `scipy`, `matplotlib`) e entry‑point `otra = "codigo.otra_unified:main"`.

### 2.2. Passos para upload

```powershell
# 1. (Opcional) Criar / ativar ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar o twine (se ainda não tiver)
pip install twine

# 3. Fazer o upload
twine upload dist/*
```
- Serão solicitados **nome de utilizador** e **token** da conta PyPI. Recomenda‑se usar um token de gravação (settings → APIs → Token de gravação) e guardá‑lo na variável de ambiente `TWINE_PASSWORD` (ou deixar o `twine` pedir interativamente).

### 2.3. Após o upload
- O pacote ficará disponível em `https://pypi.org/project/otra/`.
- Os utilizadores podem instalá‑lo com:
  ```powershell
  pip install outra==0.1.0
  ```
- O entry‑point `otra` permite rodar o script unificado diretamente:
  ```powershell
  outra A B fold   # executa os teoremas A, B e fold
  ```

### 2.4. Rotina de manutenção
- Sempre que adicionar nova funcionalidade ao `codigo/otra_unified.py`, atualize a versão em `pyproject.toml` (ex.: `version = "0.2.0"`).
- Execute `python -m build` novamente e faça upload novamente para refletir as mudanças.

---

## 3. Expandir a suite pytest

### 3.1. Estrutura atual
- 24 testes em 14 arquivos (`test_theorem_A.py`, `test_theorem_B.py`, `test_theorem_C.py`, `test_theorem_2.py`, `test_pitchfork.py`, `test_chain_transcritical.py`, `test_fold.py`, `test_fractional.py`, `test_fold_general.py`, `test_fold_network_theorem.py`, `test_fold_cost.py`, `test_casimir_hopf.py`, `test_stochastic_branch.py`, `test_sec13.py`).
- Todos os 24 testes passam (`python -m pytest tests/` — baseline 15 passed em 64 s em 15/12/2026; `test_fold_cost.py` (+3) adicionado em 21/12/2026; `test_stochastic_branch.py` (+3, F2-4) em 23/12/2026; `test_casimir_hopf.py` (+1, Matignon Ω_c(α)) em 23/12/2026; `test_sec13.py` (+2, §1.3 heterogêneos/Neumann/bacias) em 23/12/2026; os testes gravam em diretório temporário via `OTRA_OUTDIR` e não reescrevem `results.json`).

### 3.2. Como adicionar um novo teste

1. **Criar o ficheiro** `tests/test_XXX.py` com a seguinte estrutura (copiar de `test_theorem_C.py`):

   ```python
   """
   Test for Theorem XXX.
   Runs the unified script with test 'X' and verifies the generated results.
   """
   import subprocess, json, pathlib, sys

   ROOT = pathlib.Path(__file__).resolve().parent.parent
   CODE_DIR = ROOT / "codigo"
   RES_FILE = CODE_DIR / "results.json"
   SCRIPT = CODE_DIR / "otra_unified.py"

   def test_theorem_XXX():
       # Run the unified script with the desired label
       proc = subprocess.run(
           [sys.executable, str(SCRIPT), "X"],
           cwd=str(CODE_DIR),
           capture_output=True,
           text=True,
       )
       assert proc.returncode == 0, f"Script failed:\nstdout={proc.stdout}\nstderr={proc.stderr}"

       # Check that results.json was created
       assert RES_FILE.exists(), "results.json not generated"

       with open(RES_FILE, "r", encoding="utf-8") as f:
           data = json.load(f)

       # Assert the presence of the expected key, e.g. "theorem_X"
       assert "theorem_X" in data, "theorem_X missing from results.json"

       print("test_theorem_XXX PASSED")
   ```

2. **Adicionar a função ao dicionário `fn`** em `codigo/otra_unified.py` (bloco `if __name__ == "__main__":`):
   ```python
   fn = dict(
       A=test_theorem_A,
       B=test_theorem_B,
       pitch=test_pitchfork,
       chain=test_chain_transcritical,
       fold=test_fold,
       frac=test_fractional,
       C=test_theorem_C,      # já existe
       XXX=test_theorem_XXX, # <-- novo
   )
   ```
3. **Rodar o novo teste**:
   ```powershell
   python -m pytest tests/test_XXX.py -v
   ```
4. **Confirmar que o `results.json` contém o bloco esperado** (ex.: `"theorem_XXX": …`).

### 3.3. Sugestões de novos testes (ideias)

| Teste | Descrição |
|-------|-----------|
| `test_theorem_D` | Validar comportamento de γ < 1 (extinção de arestas em tempo finito). |
| `test_stability_hessian` | Verificar que o espectro do Hessiano do funcional `F` satisfaz as condições de convexidade para γ > 1. |
| `test_fractional_step` | Testar integração com passo fracionário (Caputo) por diferentes ordens α e comparar com a solução numérica `net.run`. |
| `test_parameter_sweep` | Parametriar `k`, `γ`, `c` em grade e gerar um heat‑map do minimizador `g*`. |
| `test_mpi_parallel` | Executar a simulação em múltiplos núcleos (usando `multiprocessing`) e verificar consistência dos resultados. |

### 3.4. Rotina de CI (opcional)

Criar `.github/workflows/ci.yml` para que, a cada push, o suite pytest seja executado e o pacote seja buildado:

```yaml
name: CI

on:
  push:
    branches: [ main ]
  pull_request:

jobs:
  test:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install numpy scipy matplotlib pytest
      - name: Run tests
        run: python -m pytest tests/ -v
  build:
    needs: test
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Build package
        run: python -m build
      - name: Upload to PyPI (conditional)
        if: github.event_name == 'push'
        run: twine upload dist/*
        env:
          TWINE_USERNAME: ${{ secrets.PYPI_USER }}
          TWINE_PASSWORD: ${{ secrets.PYPI_TOKEN }}
```

---

## 4. Checklist rápido (o que fazer agora)

| ✅ | Item |
|---|------|
| ✅ | **Lean** compilado (opção A ou B). |
| ✅ | **Pacote Python** `otra` buildado e pronto para `twine upload`. |
| ✅ | **Suite pytest** com 24 testes (todos verdes). |
| ✅ | **README.md** criado com descrição completa, propósito e sugestões de aplicação. |
| ✅ | **CONTINUITY.md** criado com orientações detalhadas para Lean, PyPI e pytest. |
| ⏳ | **Subir ao GitHub** (ver passo‑a‑passo abaixo). |
| — | ~~Publicar no PyPI~~ — fora de escopo por decisão do autor (18/12/2026). |
| ⏳ | **Adicionar mais testes** ou funcionalidades conforme necessidade. |

---

## 5. Como publicar no GitHub (passo‑a‑passo)

```powershell
# 1. (Se ainda não tiver) criar uma conta GitHub e um repositório vazio chamado "otra"
#    https://github.com/new   -> name: "otra", private ou public conforme desejar.

# 2. Clonar o repositório localmente (apenas para ter o histórico)
git clone https://github.com/seu_usuario/otra.git
cd outra

# 3. Copiar os ficheiros que criamos (README, CONTINUITY, .gitignore, etc.)
#    (já estão na pasta atual, caso tenham sido clonados do zip do repositório).

# 4. Adicionar, commitar e push
git add -A
git commit -m "Initial commit: OTRA project with Lean, PyPI and pytest suite"
git branch -M main
git push -u origin main

# 5. (Opcional) Marcar issues ou pull requests para futuras melhorias.
```

Após o push, o repositório estará disponível em https://github.com/seu_usuario/otra e conterá:

- `README.md` – descrição detalhada, propósito e sugestões de aplicação.
- `CONTINUITY.md` – roteiro de desenvolvimento (Lean, pacote local, pytest).
- `pyproject.toml` – configuração do pacote Python.
- `codigo/otra_unified.py` – núcleo numérico.
- `tests/` – suite de testes (24 testes).
- `lean_project/` – prova de conceito Lean 4 (`Otra.lean` núcleo puro + `Otra/Lyapunov.lean` com Mathlib; `lakefile.toml` com as duas bibliotecas; esqueletos antigos em `_arquivo/`).
- `.gitignore` – para ignorar `__pycache__`, `.lean`, `dist/`, `results.json`, etc.

---

## 6. Próximas reuniões / marcos sugeridos

| Marco | Data alvo | O que entregar |
|-------|-----------|----------------|
| **M1 – Lean compilado** | + 1 semana | ✅ Concluído (2026-11-29): `lake build` bem‑sucedido (Teorema 2 verificado), `lake exe otra` imprime a verificação e a CI valida com `axiom-audit`. |
| **M2 – ~~PyPI publicação~~** | — | Fora de escopo (18/12/2026); pacote só local. |
| **M3 – Suite pytest expandida** | + 3 semanas | Pelo menos mais 2 testes novos (`test_theorem_D`, `test_stability_hessian`). |
| **M4 – Documentação adicional** | + 4 semanas | Exemplos de uso em notebooks, guias de parámetros, diagrama de fluxo da simulação. |

---

*Fim do documento de continuidade. Qualquer dúvida ou necessidade de ajuste, basta abrir uma issue no GitHub ou contactar o mantenedor do projeto.*