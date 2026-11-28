"""
Tests for Theorem 2 (revised statement, 2026-11-28).

Theorem 2 states the GENERAL stationary identity
    D = gamma * C_gamma + (1 - gamma) * c * sum(g)
at any interior equilibrium, where D = sum g (dphi)^2 and
C_gamma = c sum g + (k/gamma) sum g^gamma.

Two test functions cover its scope:

- test_theorem_2_c0_g2: the SPECIAL CASE c=0, gamma=2 ("middle rule",
  D = 2M), verified in all three source modes, plus the envelope identity
  dJ/dg_e = (dphi_e)^2 checked per mode by finite differences.

- test_theorem_2_general_identity: the general identity for c>0 and/or
  gamma != 2. Demanding D = 2C outside c=0, gamma=2 FAILS deliberately
  (abs_D_minus_2C must be clearly non-zero). Also covers a boundary
  equilibrium (partial pruning, active support E_+).
"""
import subprocess
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE_DIR = ROOT / "codigo"
RES_FILE = CODE_DIR / "results.json"
SCRIPT = CODE_DIR / "otra_unified.py"


def _run(key):
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), key],
        cwd=str(CODE_DIR),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, f"Script failed:\nstdout={proc.stdout}\nstderr={proc.stderr}"
    assert RES_FILE.exists(), "results.json not generated"
    with open(RES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def test_theorem_2_c0_g2():
    """Special case c=0, gamma=2: D = k*sum(g^2) = 2M at the NESS, all 3 modes;
    envelope identity dJ/dg = (dphi)^2 verified per mode (finite differences)."""
    data = _run("T2")

    assert "theorem_2" in data, "theorem_2 missing from results.json"
    assert set(data["theorem_2"].keys()) >= {"neumann", "dirichlet", "thevenin"}, (
        f"missing source modes: {data['theorem_2'].keys()}"
    )

    for mode, vals in data["theorem_2"].items():
        # Identity P_diss = k * sum(g^2) = 2M must hold up to optimizer tolerance
        assert vals["abs_err"] < 1e-6, (
            f"middle rule violated for mode {mode}: |P - k*sum(g^2)| = {vals['abs_err']:.3e}"
        )
        # Stationarity of the minimizer (grad F ~ 0) guarantees the identity
        assert vals["grad_inf"] < 1e-6, (
            f"minimizer not stationary for mode {mode}: |grad F|_inf = {vals['grad_inf']:.3e}"
        )
        # Envelope identity, demonstrated separately for each boundary condition
        assert vals["envelope_err"] < 1e-6, (
            f"envelope identity dJ/dg=(dphi)^2 failed for mode {mode}: {vals['envelope_err']:.3e}"
        )

    print("test_theorem_2_c0_g2 PASSED")


def test_theorem_2_general_identity():
    """General identity D = gamma*C + (1-gamma)*c*sum(g) for c>0 and/or gamma!=2.

    Deliberate-failure criterion: requiring D = 2C outside c=0, gamma=2 must
    NOT hold (abs_D_minus_2C clearly non-zero)."""
    data = _run("T2G")

    assert "theorem_2_general" in data, "theorem_2_general missing from results.json"
    cases = data["theorem_2_general"]
    assert len(cases) >= 3, f"expected >= 3 general cases, got {list(cases)}"

    interior_seen = False
    boundary_seen = False
    for name, vals in cases.items():
        # The general identity holds at the equilibrium (interior or boundary)
        assert vals["resid_general"] < 1e-6, (
            f"general identity violated for {name}: |D - (gamma*C + (1-gamma)*c*Sg)| "
            f"= {vals['resid_general']:.3e}"
        )
        # Out-of-scope check: D = 2C must FAIL here (c>0 or gamma != 2)
        assert vals["abs_D_minus_2C"] > 1e-3, (
            f"{name}: demanding D=2C unexpectedly succeeded "
            f"(|D-2C| = {vals['abs_D_minus_2C']:.3e}); case is not c=0, gamma=2"
        )
        if vals["min_g"] > 1e-6:
            interior_seen = True
            assert vals["grad_active_inf"] < 1e-6, (
                f"{name}: interior equilibrium not stationary: "
                f"|grad F|_inf = {vals['grad_active_inf']:.3e}"
            )
        else:
            boundary_seen = True
            # Boundary: local identity only on the active support E_+
            assert vals["n_active"] < 7, f"{name}: expected a pruned equilibrium"
            assert vals["grad_active_inf"] < 1e-6, (
                f"{name}: active edges not stationary: "
                f"|grad F|_inf = {vals['grad_active_inf']:.3e}"
            )

    assert interior_seen, "no interior equilibrium among general cases"
    assert boundary_seen, "no boundary equilibrium among general cases"

    print("test_theorem_2_general_identity PASSED")


if __name__ == "__main__":
    test_theorem_2_c0_g2()
    test_theorem_2_general_identity()
