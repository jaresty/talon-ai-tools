"""The topology axis is described by the text a response contains for its reader.

Sonnet 5.5's safeguard refused any prompt carrying the old opening ("Who the reasoning is
externalised for, and what must therefore be visible in the output"), isolated by bisection on
2026-12-15 with user settings excluded; the reworded opening ran normally under the same conditions.
"""

from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC


def test_topology_axis_names_reader_and_supporting_text():
    desc = AXIS_KEY_TO_AXIS_DESC["topology"]
    assert desc.startswith("Who the response is written for, and what supporting text it therefore contains")
    assert "a future reader picking the work up later, a live observer following each step, a challenger testing each claim, or no reader at all" in desc


def test_topology_axis_drops_reasoning_externalisation_wording():
    desc = AXIS_KEY_TO_AXIS_DESC["topology"]
    assert "reasoning is externalised" not in desc
    assert "must therefore be visible in the output" not in desc
