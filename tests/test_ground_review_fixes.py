"""Guards for the external-review fixes to Ground's definition: one guard per fix."""
import re

from lib.groundPrompt import build_ground_prompt

F1 = ("A candidate retained set from a removal is committed when a new '§ completeness check:' on it is followed by "
      "'§ properties complete? yes' and it has strictly fewer properties than the source retained set; the candidate need not itself be "
      "observationally independent, because the shrink is progress and independence is re-run on the committed set. ")
F1_OLD = "A candidate retained set is committed only if it itself reaches the Ground fixed point"
F1_RERUN = "After a candidate is committed, restart the fixed-point procedure with a new completeness check on the resulting retained set and re-run observational independence on it. "

F2 = ("unless the request explicitly names that means, in which case the means is in scope as a stated constraint of the request: "
      "the indifference-across-means criterion and this admission principle apply only where the request leaves the means open, "
      "and a property about a means the request explicitly names enters the property set. ")
F2_OLD = "naming a means of production or delivery in the interpretation does not convert it into a state of the delivered artifact"

F3 = "An admissible construction is a candidate result that can be evaluated against the properties, whether or not the requester would accept it. "

F4A = ("must be weakened until no restriction in it can be removed while still expressing what the request asked for before it can be retained: "
       "for each restriction in the canonical definition, ask whether this restriction can be removed while still expressing what the request asked for, and remove it if it can")
F4A_OLD = "weakest condition the chosen interpretation entails"

F4B_DISCHARGE = "or the same line ending 'unresolved — <the case that could be neither constructed nor excluded>'"
F4B_NEVER = "a line ending 'unresolved — <the case>' never counts as 'counterexample: not found'"
F4B_VERDICT = "'§ properties complete? unresolved — <the case>'"
F4B_WITNESS = "or 'unresolved — <the case>'"
F4B_COMPLETE = "unresolved never counts as complete"

LOWER_OLD = "if no W satisfying these conditions can be constructed"
LOWER_NEW = ". If no W satisfying these conditions can be constructed"

AGNOSTIC = re.compile(r"\b(tests?|implementation|tool calls?|code|files?|edits?)\b", re.I)


def test_f1_removal_commits_on_coverage_and_shrink():
    text = build_ground_prompt()
    assert F1 in text and F1_RERUN in text
    assert F1_OLD not in text


def test_f2_named_means_is_in_scope():
    text = build_ground_prompt()
    assert F2 in text
    assert F2_OLD not in text


def test_f3_admissible_construction_defined():
    assert F3 in build_ground_prompt()


def test_f4a_minimality_is_the_removal_question():
    text = build_ground_prompt()
    assert F4A in text
    assert F4A_OLD not in text


def test_f4b_unresolved_outcome_never_complete():
    text = build_ground_prompt()
    for s in (F4B_DISCHARGE, F4B_NEVER, F4B_VERDICT, F4B_WITNESS, F4B_COMPLETE):
        assert s in text, s


def test_f5_sentence_starts_uppercase():
    text = build_ground_prompt()
    assert LOWER_NEW in text
    assert LOWER_OLD not in text.replace(LOWER_NEW, "")


def test_f6_new_wording_domain_agnostic():
    for s in (F1, F1_RERUN, F2, F3, F4A, F4B_DISCHARGE, F4B_NEVER, F4B_VERDICT, F4B_WITNESS, F4B_COMPLETE):
        assert not AGNOSTIC.search(s), s
