"""Fixtures compartilhadas da suite.

Cada teste roda o script `codigo/otra_unified.py` com `OTRA_OUTDIR` apontando
para um diretorio temporario proprio, de modo que:
  * `codigo/results.json` e as figuras versionadas NAO sao reescritos;
  * os testes sao independentes entre si (seguros para `pytest -n`).
"""
import json
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "codigo" / "otra_unified.py"


@pytest.fixture
def run_otra(tmp_path):
    """Retorna `run(*targets) -> dict` com o conteudo do results.json gerado."""

    def run(*targets):
        env = dict(os.environ, OTRA_OUTDIR=str(tmp_path))
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), *targets],
            cwd=str(tmp_path),
            env=env,
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, (
            f"Script failed:\nstdout={proc.stdout}\nstderr={proc.stderr}"
        )
        res = tmp_path / "results.json"
        assert res.exists(), "results.json not generated"
        return json.loads(res.read_text(encoding="utf-8"))

    return run
