"""Pitchfork em gamma=1 com dois canais paralelos (Teorema 4a)."""
import pytest


def test_pitchfork(run_otra):
    data = run_otra("pitch")
    assert "pitchfork" in data, "pitchfork missing from results.json"
    gammas, asym = data["pitchfork"]["gamma"], data["pitchfork"]["asym"]
    assert len(asym) == len(gammas) == 21

    for g, a in zip(gammas, asym):
        if g < 0.99:        # gamma<1: vence-o-vencedor (assimetria total)
            assert abs(a) == pytest.approx(1.0, abs=1e-6), f"gamma={g}: {a}"
        elif g > 1.01:      # gamma>1: simetria restaurada
            assert abs(a) < 1e-6, f"gamma={g}: {a}"
        else:               # gamma=1: limiar (artigo: 0.01)
            assert abs(a) == pytest.approx(0.0099, abs=1e-3), f"gamma={g}: {a}"
