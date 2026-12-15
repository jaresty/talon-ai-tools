"""Guard for clash fix C4 (ground+falsify). C1–C3 guarded retired ground text; see test_ground_root_criterion.py."""


def _composition(name):
    from lib.compositionConfig import COMPOSITIONS
    entry = next(c for c in COMPOSITIONS if c["name"] == name)
    return " ".join(v for v in entry.values() if isinstance(v, str))


def test_p4_no_dangling_gate_3():
    assert "Gate 3" not in _composition("ground+falsify")
