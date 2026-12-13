"""exhibit (method): state determined parts literally, leave undetermined parts visibly open."""
import unittest

from lib.axisConfig import (
    AXIS_KEY_TO_KANJI,
    AXIS_KEY_TO_LABEL,
    AXIS_KEY_TO_ROUTING_CONCEPT,
    AXIS_KEY_TO_VALUE,
    axis_token_metadata,
)


class ExhibitTokenTests(unittest.TestCase):
    def test_exhibit_definition(self):
        self.assertIn(
            "deciding, for each concrete thing it specifies, which parts the input determines and which it leaves open",
            AXIS_KEY_TO_VALUE["method"].get("exhibit", ""),
        )

    def test_exhibit_reciprocal_distinctions(self):
        meta = axis_token_metadata()
        def entry(tok):
            for axis in meta.values():
                if tok in axis:
                    return axis[tok]
            return {}
        mine = {d["token"] for d in entry("exhibit").get("distinctions", [])}
        for other in ("dig", "pin", "template", "formal"):
            with self.subTest(other=other):
                self.assertIn(other, mine)
                self.assertIn("exhibit", {d["token"] for d in entry(other).get("distinctions", [])})

    def test_exhibit_metadata_present(self):
        self.assertTrue(AXIS_KEY_TO_LABEL["method"].get("exhibit"))
        self.assertTrue(AXIS_KEY_TO_KANJI["method"].get("exhibit"))
        self.assertTrue(AXIS_KEY_TO_ROUTING_CONCEPT["method"].get("exhibit"))
        meta = axis_token_metadata()
        self.assertTrue(meta["method"].get("exhibit", {}).get("heuristics"))


if __name__ == "__main__":
    unittest.main()
