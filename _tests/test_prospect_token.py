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
    from talon_user.lib import axisConfig as ac

    ROOT = Path(__file__).resolve().parents[1]
    DESCRIPTION = (
        "The response treats the subject as not yet existing: it reasons from the subject's stated intent and the "
        "conditions it will meet, names each assumption about the subject's eventual form, and does not substitute "
        "an existing thing that resembles it."
    )

    class ProspectTokenTests(unittest.TestCase):
        def test_method_carries_the_definition(self) -> None:
            self.assertEqual(DESCRIPTION, ac.AXIS_KEY_TO_VALUE["method"].get("prospect"))

        def test_grammar_carries_the_definition(self) -> None:
            with (ROOT / "internal/barcli/embed/prompt-grammar.json").open(encoding="utf-8") as handle:
                grammar = json.load(handle)
            self.assertEqual(DESCRIPTION, grammar["axes"]["definitions"]["method"].get("prospect"))

        def test_distinguished_from_neighbours(self) -> None:
            meta = ac.AXIS_TOKEN_METADATA["method"].get("prospect", {})
            named = {d["token"] for d in meta.get("distinctions", [])}
            self.assertTrue({"simulation", "robust", "problem"} <= named, named)
            self.assertIn("design for something not built yet", meta.get("heuristics", []))
