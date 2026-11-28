"""
Test for Theorem 2 (middle rule / dissipation = 2 x maintenance).
Runs the unified script with test 'T2' and verifies the identity
Sigma g (dphi)^2 = k Sigma g^2 = 2M at the NESS, in all three source modes.
"""
import subprocess
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE_DIR = ROOT / "codigo"
RES_FILE = CODE_DIR / "results.json"
SCRIPT = CODE_DIR / "otra_unified.py"


def test_theorem_2():
    # Run the unified script with test 'T2'
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "T2"],
        cwd=str(CODE_DIR),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, f"Script failed:\nstdout={proc.stdout}\nstderr={proc.stderr}"

    # Check that results.json was created
    assert RES_FILE.exists(), "results.json not generated"

    with open(RES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Theorem 2 should be present
    assert "theorem_2" in data, "theorem_2 missing from results.json"

    # The three source modes must be covered
    assert set(data["theorem_2"].keys()) >= {"neumann", "dirichlet", "thevenin"}, (
        f"missing source modes: {data['theorem_2'].keys()}"
    )

    # Identity P_diss = k * sum(g^2) = 2M must hold up to optimizer tolerance
    for mode, vals in data["theorem_2"].items():
        assert vals["abs_err"] < 1e-6, (
            f"middle rule violated for mode {mode}: |P - k*sum(g^2)| = {vals['abs_err']:.3e}"
        )
        # Stationarity of the minimizer (grad F ~ 0) guarantees the identity
        assert vals["grad_inf"] < 1e-6, (
            f"minimizer not stationary for mode {mode}: |grad F|_inf = {vals['grad_inf']:.3e}"
        )

    print("test_theorem_2 PASSED")


if __name__ == "__main__":
    test_theorem_2()
