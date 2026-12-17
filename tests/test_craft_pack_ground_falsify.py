"""The craft pack is ground + falsify everywhere it is named."""
import pathlib, re
from lib.starterPacks import STARTER_PACKS
from lib.sequenceConfig import SEQUENCES

ROOT = pathlib.Path(__file__).resolve().parents[1]
OLD = "witness ground gate falsify atomic"


def test_starter_pack_craft_is_ground_falsify():
    craft = next(p for p in STARTER_PACKS if p.name == "craft")
    assert craft.command == "bar build make ground falsify"


def test_sequences_use_ground_falsify():
    blob = repr(SEQUENCES)
    assert OLD not in blob and "make ground falsify" in blob


def test_eval_harnesses_default_to_ground_falsify():
    for rel in (".claude/skills/craft-pack-eval/run-agent.sh", ".claude/skills/dispatch-eval/run-agent.sh"):
        text = (ROOT / rel).read_text()
        assert OLD not in text and "make ground falsify" in text, rel
