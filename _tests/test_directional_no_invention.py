"""Directional axis description forbids inventing details about the subject."""
import json
import unittest
from pathlib import Path

GRAMMAR = Path(__file__).parent.parent / "internal" / "barcli" / "embed" / "prompt-grammar.json"
RULE = "Facts(R) ⊆ Facts(F) ∪ Illustrations: δ changes the angle on F and adds no facts."
PRIOR = "δ is a position in the space spanned by abstract–concrete and reflect–act"


class DirectionalNoInventionTests(unittest.TestCase):
    def _desc(self) -> str:
        return json.loads(GRAMMAR.read_text())["axes"]["axis_descriptions"]["directional"]

    def test_served_directional_desc_carries_no_invention_rule(self) -> None:
        self.assertIn(RULE, self._desc())

    def test_served_directional_desc_keeps_prior_text(self) -> None:
        self.assertIn(PRIOR, self._desc())


if __name__ == "__main__":
    unittest.main()
