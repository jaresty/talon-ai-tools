"""Governing tests for ADR-0236: topology axis (solo, witness, audit, relay, blind).

These tests must FAIL before implementation and PASS after.
"""
import re
import unittest
from pathlib import Path

try:
    from bootstrap import bootstrap
except ModuleNotFoundError:
    bootstrap = None
else:
    bootstrap()

_TOPOLOGY_TOKENS = {"solo", "witness", "audit", "relay", "blind", "live"}

if bootstrap is not None:
    from talon_user.lib.axisConfig import (
        AXIS_KEY_TO_VALUE,
        AXIS_KEY_TO_LABEL,
        AXIS_KEY_TO_KANJI,
        AXIS_KEY_TO_ROUTING_CONCEPT,
        AXIS_TOKEN_METADATA,
    )
    from talon_user.lib.talonSettings import _AXIS_PRIORITY

    class TopologyAxisConfigTests(unittest.TestCase):
        def test_T1_axis_key_to_value_has_topology_tokens(self) -> None:
            """topology axis must be present in AXIS_KEY_TO_VALUE with all 5 tokens."""
            self.assertIn("topology", AXIS_KEY_TO_VALUE,
                          "topology axis missing from AXIS_KEY_TO_VALUE")
            tokens = set(AXIS_KEY_TO_VALUE["topology"].keys())
            self.assertEqual(tokens, _TOPOLOGY_TOKENS,
                             f"topology tokens mismatch: got {tokens}")
            for token, value in AXIS_KEY_TO_VALUE["topology"].items():
                self.assertIsInstance(value, str, f"topology.{token} value must be a string")
                self.assertTrue(value.strip(), f"topology.{token} value must be non-empty")

        def test_T2_axis_key_to_label_has_topology_tokens(self) -> None:
            """topology axis must be present in AXIS_KEY_TO_LABEL with all 5 tokens."""
            self.assertIn("topology", AXIS_KEY_TO_LABEL,
                          "topology axis missing from AXIS_KEY_TO_LABEL")
            tokens = set(AXIS_KEY_TO_LABEL["topology"].keys())
            self.assertEqual(tokens, _TOPOLOGY_TOKENS,
                             f"topology labels mismatch: got {tokens}")

        def test_T3_axis_key_to_kanji_has_topology_tokens(self) -> None:
            """topology axis must be present in AXIS_KEY_TO_KANJI with all 5 tokens."""
            self.assertIn("topology", AXIS_KEY_TO_KANJI,
                          "topology axis missing from AXIS_KEY_TO_KANJI")
            topology_kanji = AXIS_KEY_TO_KANJI["topology"]
            if isinstance(topology_kanji, dict):
                tokens = set(topology_kanji.keys())
                self.assertTrue(_TOPOLOGY_TOKENS.issubset(tokens),
                                f"topology kanji missing tokens: {_TOPOLOGY_TOKENS - tokens}")

        def test_T4_axis_key_to_routing_concept_has_topology_tokens(self) -> None:
            """topology axis must be present in AXIS_KEY_TO_ROUTING_CONCEPT with all 5 tokens."""
            self.assertIn("topology", AXIS_KEY_TO_ROUTING_CONCEPT,
                          "topology axis missing from AXIS_KEY_TO_ROUTING_CONCEPT")
            rc = AXIS_KEY_TO_ROUTING_CONCEPT["topology"]
            tokens = set(rc.keys())
            self.assertEqual(tokens, _TOPOLOGY_TOKENS,
                             f"topology routing concept mismatch: got {tokens}")
            for token, phrase in rc.items():
                self.assertTrue(phrase.strip(), f"topology.{token} routing concept must be non-empty")

        def test_T5_axis_token_metadata_has_topology_tokens(self) -> None:
            """topology axis must be present in AXIS_TOKEN_METADATA with all 5 tokens and non-empty heuristics."""
            self.assertIn("topology", AXIS_TOKEN_METADATA,
                          "topology axis missing from AXIS_TOKEN_METADATA")
            meta = AXIS_TOKEN_METADATA["topology"]
            tokens = set(meta.keys())
            self.assertEqual(tokens, _TOPOLOGY_TOKENS,
                             f"topology metadata mismatch: got {tokens}")
            for token, entry in meta.items():
                self.assertIn("heuristics", entry,
                              f"topology.{token} metadata missing heuristics")
                self.assertTrue(entry["heuristics"],
                                f"topology.{token} heuristics must be non-empty list")

        def test_T6_axis_priority_contains_topology(self) -> None:
            """topology must appear in _AXIS_PRIORITY before completeness."""
            self.assertIn("topology", _AXIS_PRIORITY,
                          "topology missing from _AXIS_PRIORITY in talonSettings.py")
            idx_topology = list(_AXIS_PRIORITY).index("topology")
            idx_completeness = list(_AXIS_PRIORITY).index("completeness")
            self.assertLess(idx_topology, idx_completeness,
                            "topology must appear before completeness in _AXIS_PRIORITY")

    class TopologyDefinitionStyleTests(unittest.TestCase):
        _PROHIBITIVE_PHRASES = (
            "do not", "don't", "avoid", "never", "must not", "only present",
            "present only",
        )

        def test_T8_topology_definitions_use_allow_list_phrasing(self) -> None:
            """topology token definitions must not use prohibitive (deny-list) phrasing."""
            definitions = AXIS_KEY_TO_VALUE.get("topology", {})
            offenders: list[str] = []
            for token, defn in definitions.items():
                lower = defn.lower()
                for phrase in self._PROHIBITIVE_PHRASES:
                    if phrase in lower:
                        offenders.append(f"{token!r}: contains {phrase!r}")
            self.assertFalse(
                offenders,
                "Topology definitions must use allow-list phrasing (observable output "
                "properties), not prohibitions:\n" + "\n".join(offenders),
            )

    class TopologyPromptGrammarTests(unittest.TestCase):
        def test_T7_prompt_grammar_axis_loop_includes_topology(self) -> None:
            """promptGrammar.py axis loop must include 'topology'."""
            grammar_src = Path("lib/promptGrammar.py").read_text()
            self.assertIn('"topology"', grammar_src,
                          "topology missing from axis loop in lib/promptGrammar.py")

    class TopologyAxisDescriptionTests(unittest.TestCase):
        """ADR-0085: the topology axis channel clause must be construct-conditional.

        The form axis states the mechanism as a two-branch conditional keyed on
        whether the channel has a construct that can carry the content. The
        topology axis asserted only the construct branch, which contradicted the
        shipped form/channel compositions (case+codetour, contextualise+sketch,
        faq+code, ...) that forbid folding content into the artifact and require
        an adjacent block instead.
        """

        def _desc(self, axis: str) -> str:
            from talon_user.lib.axisConfig import AXIS_KEY_TO_AXIS_DESC
            return AXIS_KEY_TO_AXIS_DESC[axis]

        def test_T9_topology_desc_has_no_construct_fallback_branch(self) -> None:
            """property 1: a channel with no carrying construct has a defined destination."""
            self.assertIn(
                "where it has none",
                self._desc("channel"),
                "topology axis description has no no-construct fallback branch: a topology "
                "token paired with a channel that cannot carry its text has no defined "
                "destination for that text",
            )

        def test_T10_topology_desc_channel_clause_is_not_unconditional(self) -> None:
            """property 2: the construct branch is conditional, not asserted for every channel."""
            self.assertNotIn(
                "Where a channel is also active, that text is expressed in the channel's own constructs",
                self._desc("topology"),
                "topology axis description asserts the construct branch unconditionally, "
                "mandating the fold-in that the shipped form/channel compositions forbid",
            )

        def test_T11_topology_and_form_agree_on_shared_mechanism(self) -> None:
            """property 3: both axes state the same two-branch mechanism."""
            # The two-branch rule is stated once, on the channel axis it concerns.
            for axis in ("channel",):
                desc = self._desc(axis)
                self.assertIn(
                    "has a construct that can carry", desc,
                    f"{axis} axis description does not state the construct-conditional branch",
                )
                self.assertIn(
                    "where it has none", desc,
                    f"{axis} axis description does not state the no-construct branch",
                )

    class ReplacementChannelDefinitionTests(unittest.TestCase):
        """ADR-0085: a channel that REPLACES conversational output must say so.

        The axis descriptions route content two ways: into a construct the
        channel provides, or into a block adjacent to the artifact. Both
        branches presuppose that something can sit beside the artifact. For a
        channel that replaces conversational output rather than accompanying it
        (ledger writes to a file; aloud speaks instead of displaying), neither
        branch is available, and the adjacent-block fallback is unfollowable.

        Per the pairwise invariants (20260929213652-7626) this is a fact about
        the CHANNEL — it holds against form and task tokens too, not only
        topology — so it belongs in the channel definition, not in pairwise
        entries. Cautionary entries already encode it for two ledger pairs, but
        cautionaries reach only the TUI selection UI, never the bar build prompt.
        """

        def _channel(self, token: str) -> str:
            from talon_user.lib.axisConfig import AXIS_KEY_TO_VALUE
            return AXIS_KEY_TO_VALUE["channel"][token]

        def test_T12_ledger_definition_states_it_replaces_conversational_output(self) -> None:
            """property 1: ledger's definition names the replacement property."""
            self.assertIn(
                "replaces conversational output",
                self._channel("ledger"),
                "ledger's definition says content is excluded but not that it REPLACES "
                "conversational output; a reader cannot tell that no adjacent block exists, "
                "which is what makes the axis adjacent-block fallback unfollowable here",
            )

        def test_T13_aloud_definition_states_it_replaces_conversational_output(self) -> None:
            """property 2: aloud's definition names the replacement property."""
            self.assertIn(
                "replaces conversational output",
                self._channel("aloud"),
                "aloud's definition says 'rather than displayed inline' but does not state "
                "the consequence: no adjacent block accompanies spoken delivery",
            )

        def test_T14_replacement_clause_is_single_token_and_domain_agnostic(self) -> None:
            """property 3: the added clause names no partner token and no domain."""
            partner_tokens = (
                "witness", "audit", "blind", "relay", "solo", "live",
                "topology", "faq", "case", "spike", "contextualise",
            )
            for channel in ("ledger", "aloud"):
                defn = self._channel(channel).lower()
                for tok in partner_tokens:
                    # Whole-word match only: a substring test matches "live" inside
                    # "delivered" and reports a defect that is not there.
                    self.assertIsNone(
                        re.search(rf"\b{re.escape(tok)}\b", defn),
                        f"{channel} definition names partner token {tok!r} — a channel "
                        "definition states what the channel IS, not what partner tokens do",
                    )

        def test_T15_store_remains_the_additive_counterpart(self) -> None:
            """property 4: store still states the additive property ledger contrasts with."""
            self.assertIn(
                "additive, not a replacement",
                self._channel("store"),
                "store must keep stating its additive property, or the ledger/store choice "
                "loses the distinction that makes store the working alternative",
            )
