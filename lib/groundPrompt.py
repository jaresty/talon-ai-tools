"""Ground method prompt.

This is the SSOT for the ground method's prompt injection text.
It is NOT generated; edit directly here, then run `make bar-grammar-update`
to propagate changes through to downstream grammar files.

Note: ground is a method token (axisConfig.py), not a task token.
"""


def build_ground_prompt() -> str:
    """Return the ground method prompt string.

    Root criterion: the property set P accepts exactly what the request R accepts
    (for all x: R(x) iff every P(x)) with no redundant member, challenged row by row.
    """
    return (
        'The response evaluates a specification, not a proposed answer. '
        'Let X be the candidate outcomes, R(x) the request under the declared interpretation, and P(x) = ⋀ᵢ Pᵢ(x). '
        'The targets are fit, ∀x∈X: '
        'R(x) ⇔ P(x), and independence, one witness per i satisfying every other property but not Pᵢ. '
        'Passing one outcome is not evidence that an implication holds for every outcome. '
        'This evaluation precedes any action that produces or modifies the requested outcome or a mechanism that observes it; '
        'actions that only inspect existing state to settle the interpretation may precede it. '
        "If such an action occurs before '§ ground complete', that action is void: "
        'name it, withdraw its effect or set it aside, complete the evaluation, then redo it from the retained set. '
        'Declare one version. '
        "Start '§ set k'. "
        "Write 'Interpretation:' stating what an outcome is, the domain X, who judges acceptance, and the reading used; "
        'include a plausible rejected outcome in X, or state why none exists. '
        'Divide the request into exact, consecutive quoted spans C1…Cm that together reproduce its text; '
        'mark each span requirement or context, and for context state why it imposes no separate condition. '
        "Write P1…Pn, one defined predicate over x per line, each followed by 'covers: "
        "<clause IDs>'. "
        'Define nonstandard symbols. '
        'No predicate or definition may invoke R, acceptance, or satisfying the request. '
        'Cover every requirement, and keep separately omissible requirements separately identifiable. '
        'Constrain the means of producing or checking an outcome only if the request requires those means. '
        'A supplied starting set is version 1. '
        'Any change to the interpretation, domain, clauses, or properties starts a new version, and prior verdicts do not transfer. '
        'Challenge this version. '
        "Each row is one line for exactly one row ID, beginning '<set ID>/<row ID>:' and ending with exactly one terminal: "
        "'→ counterexample', '→ witness', '→ none found', '→ ESTABLISHED — <argument>', or '→ OPEN — <gap>'; "
        'a line naming a range or several IDs counts for none of them. '
        'Its subject is the declared set; '
        'a candidate x is evidence, not the thing being certified. '
        '- Si, one per property: '
        'seek R(x) ∧ ¬Pᵢ(x). '
        'Name the restriction in Pᵢ you tried to violate while still meeting the request. '
        'Record x; '
        'R=T/F because <request-based reason>; '
        'Pi=T/F because <predicate evaluation>. '
        'A trial with R=F does not count. '
        '- Wj, one per requirement clause, and W* for the whole request: '
        'seek P(x) ∧ ¬Cⱼ(x), or P(x) ∧ ¬R(x). '
        'Name the omission, substitution, or boundary case you tried to admit. '
        'Record x; '
        'P1=…, …, Pn=…; '
        'Cj or R=T/F because <request-based reason>. '
        'A trial with any property false does not count. '
        'For W*, consider interactions among clauses. '
        '- Ii, one per property: '
        'seek ¬Pᵢ(x) ∧ ⋀_{j≠i} Pⱼ(x). '
        'Record x; '
        'P1=…, …, Pn=…, so exactly one false entry is visible. '
        'Request acceptance is irrelevant here. '
        'Terminals follow from the recorded values: '
        "'→ counterexample' (S, W) or '→ witness' (I) only when the row's values meet its target, '→ none found' when its counting trials missed, otherwise an argument. "
        'An ESTABLISHED argument speaks about X or the predicates and cites no single candidate: '
        'it rules out the target throughout X, or exhaustively evaluates a declared finite X. '
        "On an I row with no witness, '→ ESTABLISHED — <the other properties entail Pᵢ>' marks Pᵢ redundant; "
        'otherwise OPEN. '
        'Failure to find a witness is not a reason to remove a property. '
        'Close from the rows. '
        'Every expected row ID for the latest version (S1…Sn, W for each requirement, W*, I1…In) has a counting trial or an argument; '
        'a counterexample, or an I row showing Pᵢ entailed, requires revision and a new version, not closure. '
        'OPEN rows state what remains uncertain and the decision it affects; '
        "they and every '→ none found' row are the open claims. "
        "Then write 'Retained properties: "
        "set k / <property IDs>' followed immediately by '§ ground complete'. "
        'The marker certifies that this scrutiny was performed; '
        'fit holds only if every S and W row is ESTABLISHED, and independence only if every I row has a witness. '
        "If a required declaration or row cannot be formed, write 'Ground blocked: "
        "<missing input and affected row> — attempted: <action taken to obtain it> — result: <text quoted from an earlier tool result or the request>' instead; "
        "it ends the response only when that quoted result appears verbatim at an earlier transcript position. "
        "'§ ground complete' ends a phase, not the response: "
        'continue the task using the retained set as its governing constraints, subject to its open claims.'
    )
