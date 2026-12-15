"""Tests for composition config entries in compositionConfig.py."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib.compositionConfig import COMPOSITIONS


def _get_entry(name):
    for entry in COMPOSITIONS:
        if entry["name"] == name:
            return entry["prose"]
    return None


def _names():
    return {entry["name"] for entry in COMPOSITIONS}


# --- Removed entries must not exist ---

def test_gate_falsify_entry_absent():
    """gate+falsify composition entry was removed (absorbed by falsify definition)."""
    assert _get_entry("gate+falsify") is None


# gate+atomic is NOT absorbed into the atomic token: the durable-boundary rule
# only activates when a gate separates two atomic steps, so it is an irreducible
# gate x atomic interaction. Folding it into atomic would smuggle gate-dependence
# into a token scoped to divisibility alone, breaking atomic/gate orthogonality.
# See 20260802205744-4436 (craft refactor) -- this one entry is exempt from the
# blanket absorption plan; it is tested as a present entry below.


def test_falsify_atomic_entry_present():
    """falsify+atomic entry was re-introduced (reversing the craft-refactor absorption of
    20260802205744-4436): it carries the round-trip-economy guidance — an established
    perturb/restore falsification sequence may be driven from a single script so its
    observations return in one execution rather than one harness-imposed turn per step."""
    prose = _get_entry("falsify+atomic")
    assert prose is not None, "falsify+atomic entry not found"
    assert len(prose) > 0


def test_falsify_atomic_carries_round_trip_economy():
    """falsify+atomic must name the round-trip economy without aggregating per-assertion observations."""
    prose = _get_entry("falsify+atomic")
    assert "one round-trip per step" in prose
    assert "does not aggregate the observations" in prose


def test_falsify_atomic_is_economy_not_skip_licence():
    """The economy must not read as a licence to skip constructing an unestablished sequence."""
    prose = _get_entry("falsify+atomic")
    assert "not a licence to skip constructing the sequence" in prose


def test_atomic_ground_entry_absent():
    """atomic+ground composition entry was removed."""
    assert _get_entry("atomic+ground") is None


def test_ground_gate_falsify_atomic_chain_entry_absent():
    """ground+gate+falsify+atomic+chain multi-token entry was removed."""
    assert _get_entry("ground+gate+falsify+atomic+chain") is None


# --- Present entries have non-empty prose ---

def test_ground_falsify_entry_present():
    """ground+falsify entry must exist with non-empty prose."""
    prose = _get_entry("ground+falsify")
    assert prose is not None, "ground+falsify entry not found"
    assert len(prose) > 0


def test_ground_falsify_gate_2_less_strengthens_guard():
    """P6a': when the implementation does LESS than a property, strengthen the guard and re-run Gate 1."""
    prose = _get_entry("ground+falsify")
    assert "strengthen the guard" in prose


def test_gate_atomic_entry_present():
    """gate+atomic entry must exist: an irreducible gate x atomic interaction, not absorbed into atomic."""
    prose = _get_entry("gate+atomic")
    assert prose is not None, "gate+atomic entry not found"
    assert len(prose) > 0


def test_gate_atomic_carries_boundary_marker():
    """gate+atomic must require a durable, addressable 'Boundary:' receipt at each gate crossing."""
    prose = _get_entry("gate+atomic")
    assert "Boundary:" in prose
    assert "durable" in prose


def test_gate_atomic_requires_write_confirming_result():
    """The Boundary write must be confirmed by a qualifying prior-executed result (shoshin fix), not merely asserted."""
    prose = _get_entry("gate+atomic")
    assert "qualifying prior-executed result" in prose
    assert "write-confirming result" in prose


def test_gate_atomic_carries_boundary_blind_spot():
    """gate+atomic must carry a corrective protocol (Boundary blind-spot) that terminates on 'not found'."""
    prose = _get_entry("gate+atomic")
    assert "Boundary blind-spot" in prose
    assert "Boundary unresolvable: not" in prose


def test_gate_atomic_distinct_from_depends_atomic():
    """gate+atomic must name its distinction from depends+atomic to preserve orthogonality."""
    prose = _get_entry("gate+atomic")
    assert "depends+atomic" in prose


def test_gate_atomic_carries_authorization_allow_list():
    """A gated action must be permitted via an allow-list 'Authorized by:' marker, not a deny-list."""
    prose = _get_entry("gate+atomic")
    assert "Authorization allow-list" in prose
    assert "Authorized by:" in prose


def test_gate_atomic_authorization_requires_prior_result():
    """The 'Authorized by:' result must precede the authorizing line: the verdict cannot be co-emitted with the action it licenses (bug 2)."""
    prose = _get_entry("gate+atomic")
    # the permitting condition names that the satisfying result already exists before authorization
    assert "already exists in the transcript before the action is authorized" in prose


def test_gate_atomic_forbids_self_authorizing_conditional():
    """A license contingent on evidence the same instruction undertakes to produce is not permitted (the self-authorization escape)."""
    prose = _get_entry("gate+atomic")
    assert "contingent on evidence it also" in prose


def test_gate_atomic_carries_license_blind_spot():
    """gate+atomic must carry a License blind-spot corrective protocol terminating on 'not found'."""
    prose = _get_entry("gate+atomic")
    assert "License blind-spot" in prose
    assert "License unsupported: not found" in prose


def test_gate_atomic_gate_not_assumed_satisfied():
    """The reframe: the gate is NOT assumed satisfied but must be shown satisfied by a prior result before authorization."""
    prose = _get_entry("gate+atomic")
    assert "not assumed satisfied but must be shown satisfied" in prose


def test_ground_falsify_gate_2_more_surfaces_surplus():
    """P6a': when the implementation does MORE than the properties, emit Audit: implementation surplus and classify."""
    prose = _get_entry("ground+falsify")
    assert "Audit: implementation surplus" in prose


# --- P22: adequacy as a classification differential R_P(S) vs R_A(S) ---


# --- P11: assertion↔property map — each assertion tagged with the property it tests; bijection ---


def test_ground_falsify_ordering_before_falsify_artifact():
    """ground+falsify still requires Ground to reach § ground complete before any falsify artifact."""
    prose = _get_entry("ground+falsify")
    assert "ground complete" in prose


def test_ground_falsify_no_old_six_step_reference():
    """The old token-side six-step/audit machinery reference must be gone from the composition."""
    prose = _get_entry("ground+falsify")
    assert "six-step cycle" not in prose
    assert "Observing: property" not in prose


def test_falsify_chain_entry_present():
    """falsify+chain entry must exist with non-empty prose."""
    prose = _get_entry("falsify+chain")
    assert prose is not None, "falsify+chain entry not found"
    assert len(prose) > 0


def test_probe_falsify_entry_present():
    """probe+falsify entry must exist."""
    prose = _get_entry("probe+falsify")
    assert prose is not None, "probe+falsify entry not found"
    assert len(prose) > 0


def test_all_entries_have_prose():
    """Every composition entry must have non-empty prose."""
    for entry in COMPOSITIONS:
        assert entry.get("prose"), f"Entry '{entry['name']}' has empty or missing prose"


# --- prism+shoshin: prism's enumerated frames are the inductive contexts' admitted frames ---


def test_prism_shoshin_entry_present():
    assert _get_entry("prism+shoshin") is not None


def test_prism_shoshin_enumeration_precedes_orchestration_and_fixes_n():
    prose = _get_entry("prism+shoshin")
    assert "Orchestration: inductive (N=<n>, varied)" in prose
    assert "equals prism's stated N" in prose


def test_prism_shoshin_points_at_varied_without_redescribing_it():
    # invariant 2: what varied means belongs to shoshin's definition
    prose = _get_entry("prism+shoshin")
    assert "declared as such" not in prose
    assert "dispositions are varied" not in prose


def test_prism_shoshin_contexts_are_the_prism_blocks():
    prose = _get_entry("prism+shoshin")
    assert "same set" in prose
    assert "frame's label as its '## shoshin context <label>' header" in prose
    assert "no second set is produced" in prose


def test_prism_shoshin_reconcile_reduces_to_stable_unstable():
    prose = _get_entry("prism+shoshin")
    assert "'Stable:' and 'Unstable:'" in prose
    assert "does not satisfy this composition" in prose


def test_prism_shoshin_does_not_restate_prism_own_requirements():
    # invariant 2: prism's single-vantage-point rule belongs to prism's definition
    prose = _get_entry("prism+shoshin")
    assert "single structural vantage point" not in prose
