import json
import unittest
from pathlib import Path

try:
    from bootstrap import bootstrap
except ModuleNotFoundError:  # Talon runtime
    bootstrap = None
else:
    bootstrap()

if bootstrap is not None:
    from talon_user.lib.axisConfig import AXIS_KEY_TO_VALUE

    ROOT = Path(__file__).resolve().parents[1]
    GRAMMAR_COPIES = (
        "build/prompt-grammar.json",
        "internal/barcli/embed/prompt-grammar.json",
        "cmd/bar/testdata/grammar.json",
        "web/static/prompt-grammar.json",
    )

    # Definitions that describe an operation on the focus rather than an
    # output shape, so joined scopes are not split into per-scope sections.
    EXPECTED = {
        ("method", "adversarial"): (
            "The response examines the subject for weaknesses, and each weakness it "
            "reports names its kind (e.g. edge case, unstated assumption, failure "
            "mode, counterexample) together with the place in the subject where it "
            "occurs."
        ),
        ("method", "prioritize"): (
            "The response ranks the elements of the subject, taken as one set, by a "
            "criterion it names before ranking, so the order is explicit. Let E be the "
            "elements of the subject, taken as one set, κ the criterion the response names "
            "before ranking, and κ(e) the value of e under κ where the subject gives it. "
            "The relations are: Above(a, b) ⇔ κ(a) > κ(b); Tied(a, b) ⇔ κ(a) = κ(b); "
            "Rank(e) = 1 + the number of elements Above e. The response states κ and why it "
            "fits the decision, then Rank(e) for every e and each Tied pair; an element for "
            "which κ(e) is not given is listed unranked and not placed."
        ),
        ("form", "audit"): (
            "The response places every claim, including an opening or summary "
            "sentence, after the evidence or premise it rests on, close enough that a "
            "reader can check the claim where it stands."
        ),
    }

    def _axis_of(token: str) -> str:
        for axis, tokens in AXIS_KEY_TO_VALUE.items():
            if token in tokens:
                return axis
        raise KeyError(token)

    def _carriers(token: str) -> dict:
        axis = _axis_of(token)
        carriers = {"lib/axisConfig.py": AXIS_KEY_TO_VALUE[axis][token]}
        for path in GRAMMAR_COPIES:
            with (ROOT / path).open(encoding="utf-8") as handle:
                grammar = json.load(handle)
            carriers[path] = grammar["axes"]["definitions"][axis][token]
        return carriers

    class JoinedFocusDefinitionTests(unittest.TestCase):
        def _assert_text(self, token: str) -> None:
            expected = next(v for (_, t), v in EXPECTED.items() if t == token)
            for path, text in _carriers(token).items():
                with self.subTest(carrier=path):
                    self.assertEqual(expected, text)

        def test_adversarial_has_no_category_ordering(self) -> None:
            self._assert_text("adversarial")

        def test_prioritize_ranks_one_set(self) -> None:
            self._assert_text("prioritize")

        def test_audit_unit_is_the_claim(self) -> None:
            self._assert_text("audit")
