"""Ground method prompt.

This is the SSOT for the ground method's prompt injection text.
It is NOT generated; edit directly here, then run `make bar-grammar-update`
to propagate changes through to downstream grammar files.

Note: ground is a method token (axisConfig.py), not a task token.
"""


def build_ground_prompt() -> str:
    """Return the ground method prompt string.

    Specification-first: fit (for all x: A(x) iff every P(x)) and independence,
    recorded as a Specification with a test table.
    """
    return (
        "The response produces a Specification for the intended outcome. Declare '§ set k'. Define the outcome domain X (what an outcome is and which outcomes it includes). Define the acceptance condition A(x) from requirements C1…Cm, each with a short description and its exact source text. Define properties P1…Pn, each as a predicate over x, followed by 'covers: <Cj IDs>'. Every requirement must be covered. Let P(x) = P1(x) ∧ … ∧ Pn(x). The specification must satisfy fit, ∀x∈X: A(x) ⇔ P(x), and independence: for each Pi, an outcome satisfying every other property but not Pi. Include a case table with one row per target: S<i>: A(x) ∧ ¬Pi(x); W<j>: P(x) ∧ ¬Cj(x); W*: P(x) ∧ ¬A(x); I<i>: ¬Pi(x) ∧ every other P true. Each row records its candidate x, the relevant truth values, and one result: counterexample (S/W), witness (I), none found, or ESTABLISHED — <argument>. S, W and W* rows that share one ESTABLISHED argument may share one row (S1–S3, W1–W3, W*); each I row stands alone. none found means no candidate was found; it proves nothing. ESTABLISHED means the target is impossible throughout X or was exhaustively evaluated over finite X. An I row may establish that other properties entail Pi; mark Pi redundant. A counterexample or redundant property requires a revised specification under a new set ID; prior results do not transfer. Fit holds only when every S, W, and W* target is ESTABLISHED. Independence holds only when every I target has a witness. Finish with 'Retained properties: set k / <Pi IDs>' and '§ ground complete'. The Specification is complete before any action changes the outcome."
    )
