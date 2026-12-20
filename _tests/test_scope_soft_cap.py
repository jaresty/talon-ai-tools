"""Guard: the scope soft cap is 3, in the grammar and in the axis description."""

import json
import unittest
from pathlib import Path

import prompts.export as _export
from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC

_REPO = Path(__file__).resolve().parent.parent
_GRAMMAR_COPIES = (
    "build/prompt-grammar.json",
    "internal/barcli/embed/prompt-grammar.json",
    "cmd/bar/testdata/grammar.json",
    "web/static/prompt-grammar.json",
)


class ScopeSoftCapTests(unittest.TestCase):
    def test_generated_grammar_scope_cap_is_three(self):
        """property [1]: the freshly generated grammar caps scope at 3."""
        grammar = _export._prompt_grammar_module().prompt_grammar_payload()
        cap = grammar.get("hierarchy", {}).get("axis_soft_caps", {}).get("scope")
        self.assertEqual(cap, 3, "property [1]: payload scope cap must be 3")

    def test_committed_grammar_copies_scope_cap_is_three(self):
        """property [1]: every committed grammar copy caps scope at 3."""
        for rel in _GRAMMAR_COPIES:
            with self.subTest(copy=rel):
                grammar = json.loads((_REPO / rel).read_text(encoding="utf-8"))
                cap = grammar.get("hierarchy", {}).get("axis_soft_caps", {}).get("scope")
                self.assertEqual(cap, 3, f"property [1]: {rel} scope cap must be 3")

    def test_scope_axis_description_states_three(self):
        """property [3]: the scope axis description states the cap as three."""
        desc = AXIS_KEY_TO_AXIS_DESC.get("scope", "")
        self.assertIn("up to three scopes", desc, "property [3]: scope description must state the cap as three")
        self.assertNotIn("Up to two.", desc, "property [3]: scope description must not say 'Up to two.'")


if __name__ == "__main__":
    unittest.main()


class ScopeCombinationTests(unittest.TestCase):
    def setUp(self):
        from lib.metaPromptConfig import AXIS_INTERACTION
        self.desc = AXIS_INTERACTION

    def test_precedence_order(self):
        self.assertIn("× > ∘ > ⟨⟩ > φ[ ] > τ⟪ ⟫ > ⊕", self.desc)

    def test_join_expression(self):
        self.assertIn("R = ⊕_c τ⟪ φ[ ⟨κ, δ⟩ ( M ∘ (s₁ × s₂ × …) ) ] ⟫", self.desc)

    def test_no_output_structure_prescribed(self):
        self.assertNotIn("G1:", self.desc)
        self.assertNotIn("section", self.desc)

    def test_completeness_and_composition_clauses_kept(self):
        self.assertIn("completeness sets how far each method step goes", self.desc.lower())
        self.assertIn("composition rule for a specific pair governs", self.desc)


class MethodOverProductTests(unittest.TestCase):
    def test_method_output_computed_over_product(self):
        from lib.metaPromptConfig import AXIS_INTERACTION
        self.assertIn("m ∘ (s₁ × s₂) is one term and never m + (s₁ × s₂)", AXIS_INTERACTION)

    def test_subject_in_definitions_denotes_the_focus(self):
        from lib.metaPromptConfig import AXIS_INTERACTION
        self.assertIn(
            "In every token definition, \"the subject\" denotes F, the focus the scopes form; it denotes the raw subject only when no scope is present.",
            AXIS_INTERACTION,
        )
