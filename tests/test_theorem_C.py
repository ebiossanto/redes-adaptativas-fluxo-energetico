"""
Test for Theorem 4 of the paper (exact critical points) -- code key "C".

Nomenclature: the paper numbers its statements 1..4; the code uses short keys
(A = Theorem 1, B = Theorem 3, C = Theorem 4, pitch/fold/chain = 4(a)/4(c)/4(d)).

The enriched `theorem_C` group in codigo/results.json now checks:
- 4(c) fold: numerical solution of F'(g) = F''(g) = 0 (fsolve) against the
  closed-form E_c (error < 1e-6) and against the paper's E_c = 1.7548
  (rounding error < 1e-4);
- 4(d) transcritical: for chains with V_c = N*sqrt(c), the dynamics prunes
  the channel below V_c (g* ~ 0) and converges to the theoretical branch
  above it (error < 1e-4);
- the original flow-convergence sanity check on a small graph.
"""
import subprocess
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE_DIR = ROOT / "codigo"
RES_FILE = CODE_DIR / "results.json"
SCRIPT = CODE_DIR / "otra_unified.py"


def test_theorem_C():
    # Run the unified script with test 'C'
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "C"],
        cwd=str(CODE_DIR),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, f"Script failed:\nstdout={proc.stdout}\nstderr={proc.stderr}"

    # Check that results.json was created
    assert RES_FILE.exists(), "results.json not generated"

    with open(RES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Theorem 4 should be present
    assert "theorem_C" in data, "theorem_C missing from results.json"
    tc = data["theorem_C"]

    # Original sanity check: flow converges toward the minimizer on a small graph
    assert tc["max_dist_to_minimizer"] < 0.05, (
        f"flow did not approach the minimizer: {tc['max_dist_to_minimizer']}"
    )

    # 4(c) fold: numerical F' = F'' = 0 vs closed form vs paper's E_c = 1.7548
    fold = tc["fold"]
    assert fold["abs_err_E_c"] < 1e-6, (
        f"numerical E_c deviates from closed form: {fold['abs_err_E_c']}"
    )
    assert fold["abs_err_vs_artigo"] < 1e-4, (
        f"closed-form E_c deviates from paper's 1.7548: {fold['abs_err_vs_artigo']}"
    )

    # 4(d) transcritical: V_c = N*sqrt(c); pruned below, theoretical branch above
    c = 0.25
    for n_str, row in tc["chain"].items():
        n_ch = int(n_str)
        assert abs(row["Vc"] - n_ch * math.sqrt(c)) < 1e-12, (
            f"N={n_ch}: V_c != N*sqrt(c): {row['Vc']}"
        )
        assert row["g_num_below"] < 1e-6, (
            f"N={n_ch}: below V_c the channel should be pruned, got {row['g_num_below']}"
        )
        assert row["err_above"] < 1e-4, (
            f"N={n_ch}: g* above V_c deviates from theory: {row['err_above']}"
        )

    print("test_theorem_C PASSED")


if __name__ == "__main__":
    test_theorem_C()