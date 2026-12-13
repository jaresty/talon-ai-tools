"""test (form) is domain-agnostic: self-contained cases of conditions and outcome."""
import unittest

from lib.axisConfig import AXIS_KEY_TO_VALUE, axis_token_metadata


class GeneralTestFormTests(unittest.TestCase):
    def _def(self):
        return AXIS_KEY_TO_VALUE["form"].get("test", "")

    def test_structural_definition(self):
        self.assertIn("self-contained unit made of two distinguishable parts", self._def())

    def test_no_software_terms(self):
        for term in ("test case", "assertion", "execution", "happy path"):
            with self.subTest(term=term):
                self.assertNotIn(term, self._def())

    def test_reciprocal_distinctions(self):
        meta = axis_token_metadata()
        def entry(tok):
            for axis in meta.values():
                if tok in axis:
                    return axis[tok]
            return {}
        mine = {d["token"] for d in entry("test").get("distinctions", [])}
        for other in ("checklist", "gherkin", "table"):
            with self.subTest(other=other):
                self.assertIn(other, mine)
                self.assertIn("test", {d["token"] for d in entry(other).get("distinctions", [])})


if __name__ == "__main__":
    unittest.main()
