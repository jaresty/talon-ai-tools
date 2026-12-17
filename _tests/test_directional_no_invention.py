"""Directional axis description forbids inventing details about the subject."""
import json
import unittest
from pathlib import Path

GRAMMAR = Path(__file__).parent.parent / "internal" / "barcli" / "embed" / "prompt-grammar.json"
RULE = (
    "A directional changes the angle from which the subject is treated, never the facts about it: "
    "it introduces no detail about the subject that the subject or input does not supply, except where "
    "that detail is presented as an illustration rather than as part of the subject."
)
PRIOR = "The angle the response takes toward the subject, on a compass: abstract↑ concrete↓ reflect← act→; jog is no push."


class DirectionalNoInventionTests(unittest.TestCase):
    def _desc(self) -> str:
        return json.loads(GRAMMAR.read_text())["axes"]["axis_descriptions"]["directional"]

    def test_served_directional_desc_carries_no_invention_rule(self) -> None:
        self.assertIn(RULE, self._desc())

    def test_served_directional_desc_keeps_prior_text(self) -> None:
        self.assertIn(PRIOR, self._desc())


if __name__ == "__main__":
    unittest.main()
