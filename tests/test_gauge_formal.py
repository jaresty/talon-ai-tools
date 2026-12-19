"""gauge: detectability stated as relations over states and the means the subject gives; a means the
subject does not name may appear only as a candidate tied to the pairs of states it would separate."""

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _gauge():
    return AXIS_KEY_TO_VALUE["scope"]["gauge"]


def test_keeps_the_detection_focus():
    assert _gauge().startswith("The response focuses on how the subject's states can be detected.")


def test_means_and_readings_are_defined_over_the_subject():
    d = _gauge()
    assert "Let X be the subject's states of interest, M the means the subject gives for detecting them" in d
    assert "m(x) the reading means m gives when the subject is in state x" in d


def test_distinguishability_is_a_relation_on_readings():
    d = _gauge()
    assert "Dist(m, x, x′) ⇔ m(x) ≠ m(x′)" in d
    assert "Cls(m) is the partition of X into states m cannot tell apart" in d
    assert "Blind(x, x′) ⇔ no m ∈ M has Dist(m, x, x′)" in d
    assert "Obs(x) ⇔ for every other state x′ of interest, some m ∈ M has Dist(m, x, x′)" in d


def test_alter_covers_changing_and_depending_on_an_unread_state():
    assert "Alter(m) ⇔ applying m changes the state it reads or depends on a state it does not read" in _gauge()


def test_undetectable_states_follow_from_blindness():
    assert "A state with Blind to every other state is undetectable by M" in _gauge()


def test_means_outside_the_subject_are_candidates_tied_to_pairs():
    d = _gauge()
    assert "A means the subject does not name is not in M" in d
    assert "only together with the pairs of states it would separate, and offers no candidate that separates none" in d


def test_each_blind_pair_gets_a_candidate_preferring_no_alter():
    assert "for each Blind(x, x′), the response names a candidate c with Dist(c, x, x′), taking one with ¬Alter(c) when there is one" in _gauge()


def test_prescribes_no_line_forms():
    d = _gauge()
    for form in ("a line '", "'Blind:", "'Candidate:"):
        assert form not in d, form
