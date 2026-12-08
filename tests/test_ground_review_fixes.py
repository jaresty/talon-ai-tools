"""Guards for the external-review fixes to Ground's definition: one guard per fix."""
import re

from lib.groundPrompt import build_ground_prompt

F1 = ("A candidate retained set from a removal is committed when a new '§ completeness check:' on it is followed by "
      "'§ properties complete? yes' and it has strictly fewer properties than the source retained set; the candidate need not itself be "
      "observationally independent, because the shrink is progress and independence is re-run on the committed set. ")
F1_OLD = "A candidate retained set is committed only if it itself reaches the Ground fixed point"
F1_RERUN = "After a candidate is committed, restart the fixed-point procedure with a new completeness check on the resulting retained set and re-run observational independence on it. "

F2 = ("unless the request explicitly requires that means, in which case the means is in scope as a stated constraint of the request: "
      "the indifference-across-means criterion and this admission principle apply only where the request leaves the means open, "
      "a means the request merely names while leaving the choice open stays open, "
      "and a property about a means the request explicitly requires enters the property set. ")
F2_OLD = "naming a means of production or delivery in the interpretation does not convert it into a state of the delivered artifact"

F3 = "An admissible construction is a candidate result that can be evaluated against the properties, whether or not the requester would accept it. "

F4A = ("must be weakened until no result could satisfy the request while violating one of its restrictions before it can be retained: "
       "for each restriction the canonical definition adds, ask whether a result could satisfy the request while violating that restriction; "
       "if so, revise the definition to admit that result. A necessary restriction settles only its own check. ")
F4A_OLD = "weakest condition the chosen interpretation entails"
F4A_STALE = "most specific restriction"

F9_FORM = "'§ minimality: property [N]: minimal — restriction: \"<verbatim restriction of this property's canonical definition>\"; clause: \"<verbatim clause of the request or the chosen interpretation>\"; entails because: <why that clause entails the restriction>' once per restriction the canonical definition adds, when no accepted result violates a restriction. "
F9_LINK = "the clause string in each clause field must appear verbatim in the request or in the Interpretation: line, and the entailment reason must name the restriction it supports. "
F9_VERDICT = "A 'minimal' verdict quotes every restriction the canonical definition adds, quotes for each a clause of the request or the chosen interpretation, and shows that the clause entails the restriction; "
F9_STALE = "candidate relaxation"

F4A_SUFFICIENCY = ("A single accepted result that violates a restriction is enough to remove it; a single rejected result after relaxing a restriction is not enough to keep it, "
                   "because a restriction is kept only when a clause of the request or the chosen interpretation entails it. ")

F10 = ("The response ends before '§ ground complete' only with a 'Ground unresolved:' line followed by one '<claim> — attempted: <the check run to settle it> — "
       "result: <text quoted from an earlier tool result>' line per open claim that a 'Held:' line depends on, where the quoted result leaves the claim unsettled, "
       "used only when every remaining action is held and no available check can settle a dependency, or with a 'Ground blocked:' line that quotes the Ground step needing an input")
F10_STALE = "The one other early end is"
F10_STALE2 = "used when a verdict stays unresolved after every available construction and demonstration"

G1 = ("'Ground incomplete' alone never authorizes an early stop. When a check remains unresolved, record 'Open claim: <claim> — affects: <decision>' "
      "and continue the remaining Ground checks. ")
G1B = ("Once the relevant constraints for an action have been evaluated, perform it if it is valid under every still-possible answer to every open claim; ")
G2 = ("record each action that is not valid under every still-possible answer as 'Held: <action> — depends on: <claim> — answers: <how each possible answer would change the action> — resumes when: <what would settle it>'. "
      "If every remaining action is held and no available check can settle a dependency, end with the 'Ground unresolved:' lines above, stating what would allow work to resume; ")
H_DISCHARGE = "when no further construction can settle the case, record 'Open claim: <claim> — affects: <decision>' and continue the remaining Ground checks"
H_STALE = ("end the Ground attempt", "or end as below", "Stop only when every remaining action requires a decision the response cannot settle")
G6 = "Both early exits require that every remaining action is held and no available check can settle a dependency. "
G6_EVIDENCE = "the line ends the response only when its quoted result appears verbatim at an earlier transcript position. "

G3 = "'§ ground complete' is emitted only after every required check passes, and work delivered while a claim is unresolved is reported as uncertified. "
G4 = ("An action is valid when a '§ ground complete' derived for the current request precedes it, or when the relevant constraints for it have been evaluated "
      "and it is valid under every still-possible answer to every open claim recorded for that request. ")
G4_VOID = "occurs before '§ ground complete' without being valid under every still-possible answer to every open claim, that action is void"
G4_STALE = "An action is valid only when"
G4_STALE2 = "a 'Ground unresolved:' line for that request precedes it"

F4B_DISCHARGE = "or the same line ending 'unresolved — <the case that could be neither constructed nor excluded>'"
F4B_NEVER = "a line ending 'unresolved — <the case>' never counts as 'counterexample: not found'"
F4B_VERDICT = "'§ properties complete? unresolved — <the case>'"
F4B_WITNESS = "or 'unresolved — <the case>'"
F4B_COMPLETE = "unresolved never counts as complete"

F7_VERDICT = ("A witness that violates only [K] establishes independence. A demonstration that the remaining retained properties entail [K] establishes redundancy, "
              "and [K] is then resolved by removal or merge as below. If neither is available, record 'Open claim: <claim> — affects: <decision>' and continue the remaining Ground checks; "
              "'Ground blocked:' is reserved for a specific missing input, and unresolved never counts as complete. ")
F7_OLD = "If no W satisfying these conditions can be constructed"

F8 = ("Before Step 2, emit '§ constraint coverage: property [N]: covers {<constraint>, <constraint>, ...}'; if the property covers one separately-stated request constraint "
      "and the request distinguishes no boundary within it, emit '§ atomic: property [N]: \"<verbatim canonical definition>\" — single request constraint, no request-distinguished boundary: <the constraint>.' "
      "immediately and skip Steps 2 and 3. ")

LOWER_OLD = "if no W satisfying these conditions can be constructed"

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
    assert F4A_STALE not in text
    assert F4A_SUFFICIENCY in text


def test_f4b_unresolved_outcome_never_complete():
    text = build_ground_prompt()
    for s in (F4B_DISCHARGE, F4B_NEVER, F4B_VERDICT, F4B_WITNESS, F4B_COMPLETE):
        assert s in text, s


def test_f7_unsettled_independence_ends_unresolved():
    text = build_ground_prompt()
    assert F7_VERDICT in text
    assert F7_OLD not in text
    assert F10 in text
    assert F10_STALE not in text
    assert F10_STALE2 not in text


def test_f8_single_constraint_is_atomic_before_step_2():
    text = build_ground_prompt()
    assert F8 in text
    assert text.index(F8) < text.index("Step 2 — Introduce provisional sub-properties.")


def test_g1_incomplete_alone_never_stops():
    text = build_ground_prompt()
    assert G1 in text
    assert text.index(G1) < text.index(G1B)


def test_g1b_action_proceeds_when_valid_under_every_open_answer():
    assert G1B in build_ground_prompt()


def test_g2_dependent_actions_are_held_and_unresolved_ends_only_when_all_held():
    assert G2 in build_ground_prompt()


def test_g6_both_early_exits_share_the_stopping_condition():
    text = build_ground_prompt()
    assert G6 in text
    assert text.index(G6_EVIDENCE) < text.index(G6) < text.index(G1)


def test_g5_earlier_checks_record_an_open_claim_instead_of_ending():
    text = build_ground_prompt()
    assert H_DISCHARGE in text
    for stale in H_STALE:
        assert stale not in text, stale


def test_g3_certification_needs_every_check_and_delivery_is_marked():
    assert G3 in build_ground_prompt()


def test_g4_validity_exempts_actions_independent_of_the_claim():
    text = build_ground_prompt()
    assert G4 in text and G4_VOID in text
    assert G4_STALE2 not in text
    assert G4_STALE not in text


def test_f9_minimal_record_witnesses_every_restriction():
    text = build_ground_prompt()
    for s in (F9_FORM, F9_LINK, F9_VERDICT):
        assert s in text, s
    assert F9_STALE not in text


def test_f5_sentence_starts_uppercase():
    assert LOWER_OLD not in build_ground_prompt()


def test_f6_new_wording_domain_agnostic():
    for s in (F1, F1_RERUN, F2, F3, F4A, F4A_SUFFICIENCY, F7_VERDICT, F8, F9_FORM, F9_LINK, F9_VERDICT, F10, G1, G1B, G2, G3, G4, G6, H_DISCHARGE, F4B_DISCHARGE, F4B_NEVER, F4B_VERDICT, F4B_WITNESS, F4B_COMPLETE):
        assert not AGNOSTIC.search(s), s
