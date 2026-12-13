"""template: slots mark what varies between uses; what stays the same may be fixed text."""
import unittest
from pathlib import Path

from lib.axisConfig import AXIS_KEY_TO_VALUE

SRC = (Path(__file__).parent.parent / "lib" / "axisConfig.py").read_text()


class TemplateVariabilityTests(unittest.TestCase):
    def _def(self):
        return AXIS_KEY_TO_VALUE["form"].get("template", "")

    def test_slots_are_varying_positions(self):
        self.assertIn("every position whose content varies between uses", self._def())

    def test_instance_values_stay_slots(self):
        self.assertIn("even where the input supplies a value for one particular use", self._def())

    def test_constant_content_may_be_fixed(self):
        self.assertIn("Content that stays the same across every use may appear as fixed text", self._def())

    def test_no_stale_dependent_wording(self):
        for stale in ("every content position is an empty labeled slot", "leaves every content position as an empty slot"):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, " ".join(SRC.split()))


if __name__ == "__main__":
    unittest.main()
