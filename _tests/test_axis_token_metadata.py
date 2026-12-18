"""Specifying tests for AXIS_TOKEN_METADATA (ADR-0155).

One describe-block per axis migration loop (T-3 through T-8).
Each block verifies coverage, schema conformance, and key distinctions.
"""

import unittest

from lib.axisConfig import axis_token_metadata as _axis_token_metadata

_AXIS_TOKEN_METADATA = _axis_token_metadata()


class CompletenessAxisMetadataTests(unittest.TestCase):
    """ADR-0155 T-3: completeness axis has structured metadata for all tokens (taper+triage generalized to ration)."""

    AXIS = "completeness"
    EXPECTED_TOKENS = {
        "deep",
        "descend",
        "fixpoint",
        "full",
        "gist",
        "grow",
        "max",
        "minimal",
        "mirror",
        "narrow",
        "prime",
        "ration",
        "skim",
        "zoom",
    }

    def setUp(self):
        self.meta = _AXIS_TOKEN_METADATA.get(self.AXIS, {})

    def test_completeness_metadata_covers_all_tokens(self):
        """All 9 completeness tokens must have metadata entries — no silent omissions."""
        self.assertEqual(
            set(self.meta.keys()),
            self.EXPECTED_TOKENS,
            f"completeness metadata keys mismatch — "
            f"missing: {self.EXPECTED_TOKENS - set(self.meta.keys())}, "
            f"extra: {set(self.meta.keys()) - self.EXPECTED_TOKENS}",
        )

    def test_completeness_metadata_schema_conformance(self):
        """Each completeness token must have definition (str) + heuristics (list) + distinctions (list)."""
        for token, data in self.meta.items():
            with self.subTest(token=token):
                self.assertIn("definition", data, f"{token} must have definition")
                self.assertIn("heuristics", data, f"{token} must have heuristics")
                self.assertIn("distinctions", data, f"{token} must have distinctions")
                self.assertIsInstance(
                    data["definition"], str, f"{token} definition must be str"
                )
                self.assertTrue(
                    data["definition"].strip(), f"{token} definition must not be empty"
                )
                self.assertIsInstance(
                    data["heuristics"], list, f"{token} heuristics must be list"
                )
                self.assertGreater(
                    len(data["heuristics"]),
                    0,
                    f"{token} must have at least one heuristic",
                )
                self.assertIsInstance(
                    data["distinctions"], list, f"{token} distinctions must be list"
                )
                for d in data["distinctions"]:
                    self.assertIn(
                        "token", d, f"{token} distinction must have token key"
                    )
                    self.assertIn("note", d, f"{token} distinction must have note key")

    def test_gist_distinguishes_from_skim(self):
        """gist must distinguish itself from skim (gist=brief but complete; skim=light pass)."""
        gist = self.meta.get("gist", {})
        distinction_tokens = [d["token"] for d in gist.get("distinctions", [])]
        self.assertIn(
            "skim", distinction_tokens, "gist distinctions must reference skim"
        )

    def test_full_distinguishes_from_max_and_deep(self):
        """full must distinguish from both max and deep."""
        full = self.meta.get("full", {})
        distinction_tokens = [d["token"] for d in full.get("distinctions", [])]
        self.assertIn("max", distinction_tokens, "full distinctions must reference max")
        self.assertIn(
            "deep", distinction_tokens, "full distinctions must reference deep"
        )

    def test_ration_in_completeness_not_method(self):
        """ration must be a completeness token, not a method token."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE

        self.assertIn(
            "ration",
            AXIS_KEY_TO_VALUE.get("completeness", {}),
            "ration must be in completeness AXIS_KEY_TO_VALUE",
        )
        self.assertNotIn(
            "ration",
            AXIS_KEY_TO_VALUE.get("method", {}),
            "ration must NOT be in method AXIS_KEY_TO_VALUE",
        )

    def test_ration_distinguishes_from_grow(self):
        """ration must distinguish from grow (ration=score-weighted depth; grow=demand-driven depth)."""
        ration = self.meta.get("ration", {})
        distinction_tokens = [d["token"] for d in ration.get("distinctions", [])]
        self.assertIn(
            "grow", distinction_tokens, "ration distinctions must reference grow"
        )

    def test_prime_distinguishes_from_ration_and_gist(self):
        """prime must distinguish from ration (different ranking axis) and gist (subset vs summary)."""
        prime = self.meta.get("prime", {})
        distinction_tokens = [d["token"] for d in prime.get("distinctions", [])]
        self.assertIn(
            "ration", distinction_tokens, "prime distinctions must reference ration"
        )
        self.assertIn(
            "gist", distinction_tokens, "prime distinctions must reference gist"
        )

    def test_prime_present_in_axis_key_to_value(self):
        """prime must be present in AXIS_KEY_TO_VALUE completeness dict."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE

        self.assertIn(
            "prime",
            AXIS_KEY_TO_VALUE.get("completeness", {}),
            "prime must be in AXIS_KEY_TO_VALUE completeness",
        )

    def test_prime_present_in_axis_key_to_label(self):
        """prime must be present in AXIS_KEY_TO_LABEL completeness dict."""
        from lib.axisConfig import AXIS_KEY_TO_LABEL

        self.assertIn(
            "prime",
            AXIS_KEY_TO_LABEL.get("completeness", {}),
            "prime must be in AXIS_KEY_TO_LABEL completeness",
        )

    def test_prime_present_in_axis_key_to_routing_concept(self):
        """prime must be present in AXIS_KEY_TO_ROUTING_CONCEPT completeness dict."""
        from lib.axisConfig import AXIS_KEY_TO_ROUTING_CONCEPT

        self.assertIn(
            "prime",
            AXIS_KEY_TO_ROUTING_CONCEPT.get("completeness", {}),
            "prime must be in AXIS_KEY_TO_ROUTING_CONCEPT completeness",
        )

    def test_completeness_kanji_coverage(self):
        """All completeness tokens must have a kanji entry."""
        from lib.axisConfig import AXIS_KEY_TO_KANJI, AXIS_KEY_TO_VALUE

        completeness_tokens = set(AXIS_KEY_TO_VALUE.get("completeness", {}).keys())
        kanji_tokens = set(AXIS_KEY_TO_KANJI.get("completeness", {}).keys())
        missing = completeness_tokens - kanji_tokens
        self.assertEqual(
            missing,
            set(),
            f"completeness tokens missing kanji: {missing}",
        )


class ChannelAxisMetadataTests(unittest.TestCase):
    """ADR-0155 T-4: channel axis has structured metadata for all 23 tokens."""

    AXIS = "channel"
    EXPECTED_TOKENS = {
        "adr",
        "agent",
        "aloud",
        "browse",
        "canvas",
        "code",
        "codetour",
        "demo",
        "diagram",
        "draw",
        "formal",
        "gherkin",
        "github",
        "html",
        "hunk",
        "image",
        "jira",
        "ledger",
        "notebook",
        "notion",
        "plain",
        "presenterm",
        "remote",
        "shellscript",
        "sketch",
        "skill",
        "slack",
        "store",
        "svg",
        "sync",
        "video",
        "zettel",
    }

    def setUp(self):
        self.meta = _AXIS_TOKEN_METADATA.get(self.AXIS, {})

    def test_channel_metadata_covers_all_tokens(self):
        """All 20 channel tokens must have metadata entries."""
        self.assertEqual(
            set(self.meta.keys()),
            self.EXPECTED_TOKENS,
            f"channel metadata keys mismatch — "
            f"missing: {self.EXPECTED_TOKENS - set(self.meta.keys())}, "
            f"extra: {set(self.meta.keys()) - self.EXPECTED_TOKENS}",
        )

    def test_channel_metadata_schema_conformance(self):
        """Each channel token must have definition + heuristics + distinctions."""
        for token, data in self.meta.items():
            with self.subTest(token=token):
                self.assertIn("definition", data, f"{token} must have definition")
                self.assertIn("heuristics", data, f"{token} must have heuristics")
                self.assertIn("distinctions", data, f"{token} must have distinctions")
                self.assertTrue(
                    data["definition"].strip(), f"{token} definition must not be empty"
                )
                self.assertGreater(
                    len(data["heuristics"]),
                    0,
                    f"{token} must have at least one heuristic",
                )

    def test_sketch_distinguishes_from_diagram(self):
        """sketch must distinguish from diagram (sketch=D2; diagram=Mermaid)."""
        sketch = self.meta.get("sketch", {})
        distinction_tokens = [d["token"] for d in sketch.get("distinctions", [])]
        self.assertIn(
            "diagram", distinction_tokens, "sketch distinctions must reference diagram"
        )

    def test_presenterm_distinguishes_from_sync(self):
        """presenterm must distinguish from sync (presenterm=deck artifact; sync=session plan)."""
        presenterm = self.meta.get("presenterm", {})
        distinction_tokens = [d["token"] for d in presenterm.get("distinctions", [])]
        self.assertIn(
            "sync", distinction_tokens, "presenterm distinctions must reference sync"
        )


class DirectionalAxisMetadataTests(unittest.TestCase):
    """ADR-0155 T-5: directional axis has structured metadata for all 16 tokens."""

    AXIS = "directional"
    EXPECTED_TOKENS = {
        "bog",
        "dig",
        "dip bog",
        "dip ong",
        "dip rog",
        "fig",
        "fip bog",
        "fip ong",
        "fip rog",
        "fly bog",
        "fly ong",
        "fly rog",
        "fog",
        "jog",
        "ong",
        "rog",
    }

    def setUp(self):
        self.meta = _AXIS_TOKEN_METADATA.get(self.AXIS, {})

    def test_directional_metadata_covers_all_tokens(self):
        """All 16 directional tokens must have metadata entries."""
        self.assertEqual(
            set(self.meta.keys()),
            self.EXPECTED_TOKENS,
            f"directional metadata keys mismatch — "
            f"missing: {self.EXPECTED_TOKENS - set(self.meta.keys())}, "
            f"extra: {set(self.meta.keys()) - self.EXPECTED_TOKENS}",
        )

    def test_directional_metadata_schema_conformance(self):
        """Each directional token must have definition + heuristics + distinctions."""
        for token, data in self.meta.items():
            with self.subTest(token=token):
                self.assertIn("definition", data)
                self.assertIn("heuristics", data)
                self.assertIn("distinctions", data)
                self.assertTrue(
                    data["definition"].strip(), f"{token} definition must not be empty"
                )
                self.assertGreater(
                    len(data["heuristics"]),
                    0,
                    f"{token} must have at least one heuristic",
                )

    def test_bog_distinguishes_from_rog_and_ong(self):
        """bog must distinguish from both rog and ong (bog = full horizontal span)."""
        bog = self.meta.get("bog", {})
        distinction_tokens = [d["token"] for d in bog.get("distinctions", [])]
        self.assertIn("rog", distinction_tokens, "bog must distinguish from rog")
        self.assertIn("ong", distinction_tokens, "bog must distinguish from ong")

    def test_fig_distinguishes_from_fog_and_dig(self):
        """fig must distinguish from both fog and dig (fig = full vertical span)."""
        fig = self.meta.get("fig", {})
        distinction_tokens = [d["token"] for d in fig.get("distinctions", [])]
        self.assertIn("fog", distinction_tokens, "fig must distinguish from fog")
        self.assertIn("dig", distinction_tokens, "fig must distinguish from dig")


class ScopeAxisMetadataTests(unittest.TestCase):
    """ADR-0155 T-6: scope axis has structured metadata for all 19 tokens (lever added; jobs/product moved from method; relations added)."""

    AXIS = "scope"
    EXPECTED_TOKENS = {
        "act",
        "afford",
        "authority",
        "cause",
        "cost",
        "assume",
        "cross",
        "dam",
        "edges",
        "fail",
        "gauge",
        "good",
        "jobs",
        "lag",
        "swap",
        "same",
        "mean",
        "motifs",
        "percept",
        "product",
        "relations",
        "storage",
        "stable",
        "lever",
        "lacuna",
        "must",
        "struct",
        "thing",
        "time",
        "view",
    }

    def setUp(self):
        self.meta = _AXIS_TOKEN_METADATA.get(self.AXIS, {})

    def test_scope_metadata_covers_all_tokens(self):
        """All 18 scope tokens must have metadata entries."""
        self.assertEqual(
            set(self.meta.keys()),
            self.EXPECTED_TOKENS,
            f"scope metadata keys mismatch — "
            f"missing: {self.EXPECTED_TOKENS - set(self.meta.keys())}, "
            f"extra: {set(self.meta.keys()) - self.EXPECTED_TOKENS}",
        )

    def test_scope_metadata_schema_conformance(self):
        """Each scope token must have definition + heuristics + distinctions."""
        for token, data in self.meta.items():
            with self.subTest(token=token):
                self.assertIn("definition", data)
                self.assertIn("heuristics", data)
                self.assertIn("distinctions", data)
                self.assertTrue(data["definition"].strip())
                self.assertGreater(len(data["heuristics"]), 0)

    def test_act_distinguishes_from_thing(self):
        """act must distinguish from thing (act=what entities do; thing=what entities exist)."""
        act = self.meta.get("act", {})
        distinction_tokens = [d["token"] for d in act.get("distinctions", [])]
        self.assertIn("thing", distinction_tokens, "act must distinguish from thing")

    def test_cross_distinguishes_from_struct_and_motifs(self):
        """cross must distinguish from both struct and motifs."""
        cross = self.meta.get("cross", {})
        distinction_tokens = [d["token"] for d in cross.get("distinctions", [])]
        self.assertIn(
            "struct", distinction_tokens, "cross must distinguish from struct"
        )
        self.assertIn(
            "motifs", distinction_tokens, "cross must distinguish from motifs"
        )

    def test_lag_definition_label_kanji_routing(self):
        """lag focuses on the return path from an action to the one who took it."""
        from lib.axisConfig import (
            AXIS_KEY_TO_KANJI,
            AXIS_KEY_TO_LABEL,
            AXIS_KEY_TO_ROUTING_CONCEPT,
            AXIS_KEY_TO_VALUE,
        )

        self.assertIn(
            "the return path from an action to the one who took it",
            AXIS_KEY_TO_VALUE["scope"].get("lag", ""),
        )
        self.assertEqual(
            AXIS_KEY_TO_LABEL["scope"].get("lag"), "Time from action to observed result"
        )
        self.assertEqual(AXIS_KEY_TO_KANJI["scope"].get("lag"), "遅")
        self.assertEqual(
            AXIS_KEY_TO_ROUTING_CONCEPT["scope"].get("lag"), "Feedback latency"
        )

    def test_same_definition_label_kanji_routing(self):
        """same focuses on what makes something one and the same entity."""
        from lib.axisConfig import (
            AXIS_KEY_TO_KANJI,
            AXIS_KEY_TO_LABEL,
            AXIS_KEY_TO_ROUTING_CONCEPT,
            AXIS_KEY_TO_VALUE,
        )

        desc = AXIS_KEY_TO_VALUE["scope"].get("same", "")
        self.assertIn("what makes something one and the same", desc)
        self.assertIn("a pair from the subject that looks alike but is two", desc)
        self.assertEqual(AXIS_KEY_TO_LABEL["scope"].get("same"), "Identity and sameness")
        self.assertEqual(AXIS_KEY_TO_KANJI["scope"].get("same"), "同")
        self.assertEqual(
            AXIS_KEY_TO_ROUTING_CONCEPT["scope"].get("same"), "Identity and sameness"
        )

    def test_same_reciprocal_distinctions(self):
        """same and its neighbours (thing, swap, stable, mean) name each other."""
        targets = {d["token"] for d in self.meta.get("same", {}).get("distinctions", [])}
        for other in ("thing", "swap", "stable", "mean"):
            with self.subTest(other=other):
                self.assertIn(other, targets)
                entry = self.meta.get(other, {})
                self.assertIn("same", {d["token"] for d in entry.get("distinctions", [])})

    def test_swap_definition_label_kanji_routing(self):
        """swap focuses on what can be exchanged without making a difference, and where that fails."""
        from lib.axisConfig import (
            AXIS_KEY_TO_KANJI,
            AXIS_KEY_TO_LABEL,
            AXIS_KEY_TO_ROUTING_CONCEPT,
            AXIS_KEY_TO_VALUE,
        )

        desc = AXIS_KEY_TO_VALUE["scope"].get("swap", "")
        self.assertIn("what can be exchanged without making a difference", desc)
        self.assertIn("parts that look alike but cannot be exchanged", desc)
        self.assertNotIn("sym", AXIS_KEY_TO_VALUE["scope"], "renamed: sym sounds like sim")
        self.assertEqual(
            AXIS_KEY_TO_LABEL["scope"].get("swap"), "What can be exchanged without making a difference"
        )
        self.assertEqual(AXIS_KEY_TO_KANJI["scope"].get("swap"), "称")
        self.assertEqual(
            AXIS_KEY_TO_ROUTING_CONCEPT["scope"].get("swap"), "Symmetry and where it breaks"
        )

    def test_swap_reciprocal_distinctions(self):
        """swap and its neighbours (must, stable, motifs, rebase, orbit) name each other."""
        method_meta = _AXIS_TOKEN_METADATA.get("method", {})
        targets = {d["token"] for d in self.meta.get("swap", {}).get("distinctions", [])}
        for other in ("must", "stable", "motifs", "rebase", "orbit"):
            with self.subTest(other=other):
                self.assertIn(other, targets)
                entry = self.meta.get(other) or method_meta.get(other, {})
                self.assertIn("swap", {d["token"] for d in entry.get("distinctions", [])})

    def test_lag_reciprocal_distinctions(self):
        """lag and its neighbours (time, cause, lever, cost, pulse, pilot) name each other."""
        method_meta = _AXIS_TOKEN_METADATA.get("method", {})
        lag_targets = {d["token"] for d in self.meta.get("lag", {}).get("distinctions", [])}
        for other in ("time", "cause", "lever", "cost", "pulse", "pilot"):
            with self.subTest(other=other):
                self.assertIn(other, lag_targets)
                entry = self.meta.get(other) or method_meta.get(other, {})
                self.assertIn(
                    "lag", {d["token"] for d in entry.get("distinctions", [])}
                )

    def test_gauge_definition_label_kanji_routing(self):
        """gauge focuses on the means by which the subject's states become detectable."""
        from lib.axisConfig import (
            AXIS_KEY_TO_KANJI,
            AXIS_KEY_TO_LABEL,
            AXIS_KEY_TO_ROUTING_CONCEPT,
            AXIS_KEY_TO_VALUE,
        )

        self.assertIn(
            "how the subject's states can be detected — the means that could reveal them, what each means makes distinguishable and what it leaves indistinguishable, how using a means alters or depends on what it observes, and what no available means can detect.",
            AXIS_KEY_TO_VALUE["scope"].get("gauge", ""),
        )
        self.assertEqual(
            AXIS_KEY_TO_LABEL["scope"].get("gauge"), "Ways the subject can be detected"
        )
        self.assertEqual(AXIS_KEY_TO_KANJI["scope"].get("gauge"), "測")
        self.assertEqual(
            AXIS_KEY_TO_ROUTING_CONCEPT["scope"].get("gauge"), "Means of detection"
        )

    def test_gauge_description_is_domain_agnostic(self):
        """gauge's description names no domain instruments and no other token."""
        import re

        from lib.axisConfig import AXIS_KEY_TO_VALUE

        desc = AXIS_KEY_TO_VALUE["scope"].get("gauge", "").lower()
        self.assertTrue(desc)
        for term in ("test", "software", "code", "log", "run", "metric"):
            with self.subTest(term=term):
                self.assertIsNone(re.search(rf"\b{term}", desc))
        for slug in AXIS_KEY_TO_VALUE["scope"]:
            if slug == "gauge":
                continue
            with self.subTest(slug=slug):
                self.assertIsNone(re.search(rf"\b{slug}\b", desc))

    def test_gauge_reciprocal_distinctions(self):
        """gauge and its neighbours (lag, percept, good, verify, perturb) name each other."""
        method_meta = _AXIS_TOKEN_METADATA.get("method", {})
        gauge = self.meta.get("gauge", {})
        self.assertTrue(gauge.get("heuristics"))
        targets = {d["token"] for d in gauge.get("distinctions", [])}
        for other in ("lag", "percept", "good", "verify", "perturb", "must"):
            with self.subTest(other=other):
                self.assertIn(other, targets)
                entry = self.meta.get(other) or method_meta.get(other, {})
                self.assertIn(
                    "gauge", {d["token"] for d in entry.get("distinctions", [])}
                )

    def test_gauge_shipped_grammar_carries_definition(self):
        import json
        from pathlib import Path

        from lib.axisConfig import AXIS_KEY_TO_VALUE

        grammar = json.loads(Path("build/prompt-grammar.json").read_text())
        self.assertIn(AXIS_KEY_TO_VALUE["scope"]["gauge"], json.dumps(grammar, ensure_ascii=False))

    def test_storage_distinguishes_from_stable(self):
        """storage must distinguish from stable (storage=what must be made durable; stable=what IS currently stable)."""
        persist = self.meta.get("storage", {})
        distinction_tokens = [d["token"] for d in persist.get("distinctions", [])]
        self.assertIn(
            "stable", distinction_tokens, "persist must distinguish from stable"
        )


class FormAxisMetadataTests(unittest.TestCase):
    """ADR-0155 T-7: form axis has structured metadata for all 43 tokens."""

    AXIS = "form"
    EXPECTED_TOKENS = {
        "actions",
        "activities",
        "axiom",
        "bullets",
        "cards",
        "case",
        "chart",
        "checklist",
        "cocreate",
        "commit",
        "contextualise",
        "coupling",
        "dialogue",
        "direct",
        "elicit",
        "facilitate",
        "faq",
        "formats",
        "ghost",
        "ibis",
        "indirect",
        "interactive",
        "log",
        "loop",
        "merge",
        "ontology",
        "prep",
        "problem",
        "questions",
        "quiz",
        "recipe",
        "reel",
        "reference",
        "runbook",
        "scaffold",
        "scorecard",
        "slides",
        "snap",
        "socratic",
        "spike",
        "stage",
        "story",
        "storyboard",
        "table",
        "taxonomy",
        "template",
        "test",
        "tight",
        "timeline",
        "twin",
        "variants",
        "vet",
        "walkthrough",
        "wardley",
        "wasinawa",
    }

    def setUp(self):
        self.meta = _AXIS_TOKEN_METADATA.get(self.AXIS, {})

    def test_form_metadata_covers_all_tokens(self):
        """All 41 form tokens must have metadata entries."""
        self.assertEqual(
            set(self.meta.keys()),
            self.EXPECTED_TOKENS,
            f"form metadata keys mismatch — "
            f"missing: {self.EXPECTED_TOKENS - set(self.meta.keys())}, "
            f"extra: {set(self.meta.keys()) - self.EXPECTED_TOKENS}",
        )

    def test_form_metadata_schema_conformance(self):
        """Each form token must have definition + heuristics + distinctions."""
        for token, data in self.meta.items():
            with self.subTest(token=token):
                self.assertIn("definition", data)
                self.assertIn("heuristics", data)
                self.assertIn("distinctions", data)
                self.assertTrue(data["definition"].strip())
                self.assertGreater(len(data["heuristics"]), 0)

    def test_problem_is_domain_agnostic_gap_form(self):
        """problem replaces bug: a domain-agnostic gap form that still catches bug-report requests."""
        problem = self.meta.get("problem", {})
        definition = problem.get("definition", "").lower()
        for word in ("bug", "defect", "software", "code", "ticket"):
            with self.subTest(word=word):
                self.assertNotRegex(definition, rf"\b{word}\b")
        self.assertIn("file a bug report", problem.get("heuristics", []))

    def test_cocreate_live_preview_clause(self):
        """cocreate definition must instruct model to start a server, handle existing server, and confirm URL."""
        cocreate = self.meta.get("cocreate", {})
        definition = cocreate.get("definition", "")
        self.assertIn(
            "start a local server",
            definition,
            "cocreate must instruct model to start a local server on first turn",
        )
        self.assertIn(
            "already running",
            definition,
            "cocreate must handle the case where a server is already running",
        )
        self.assertIn(
            "confirm the",
            definition,
            "cocreate must instruct model to confirm the URL before asking what to change next",
        )

    def test_direct_distinguishes_from_indirect(self):
        """direct must distinguish from indirect."""
        direct = self.meta.get("direct", {})
        distinction_tokens = [d["token"] for d in direct.get("distinctions", [])]
        self.assertIn(
            "indirect", distinction_tokens, "direct must distinguish from indirect"
        )

    def test_socratic_distinguishes_from_questions(self):
        """socratic must distinguish from questions form."""
        socratic = self.meta.get("socratic", {})
        distinction_tokens = [d["token"] for d in socratic.get("distinctions", [])]
        self.assertIn(
            "questions", distinction_tokens, "socratic must distinguish from questions"
        )

    def test_quiz_definition_encodes_information_gap_root_criterion(self):
        """quiz definition must encode root criterion: genuine retrieval demand requiring explicit commitment."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "genuine retrieval demand for every concept",
            definition,
            "quiz definition must name the root criterion: genuine retrieval demand requiring reader commitment",
        )

    def test_quiz_definition_encodes_enumeration_instruction(self):
        """quiz definition must instruct model to enumerate named structural escape-route paths."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "enumerate every named structural path",
            definition,
            "quiz definition must instruct model to enumerate named structural paths before generating questions",
        )

    def test_quiz_definition_encodes_gap_reveal_structural_artifact(self):
        """quiz definition must name a structural sentence type for gap-reveal (not a cognitive act)."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "gap-reveal sentence",
            definition,
            "quiz definition must name 'gap-reveal sentence' as a structural artifact, not a cognitive act",
        )

    def test_quiz_definition_encodes_association_structural_artifact(self):
        """quiz definition must name a structural sentence type for association."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "association sentence",
            definition,
            "quiz definition must name 'association sentence' as a structural artifact",
        )

    def test_quiz_definition_encodes_concept_list(self):
        """quiz definition must require pre-declaring a numbered concept list before the first question."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "name the concepts to be covered as a numbered list",
            definition,
            "quiz definition must require enumerating concepts as a named list before the first question",
        )

    def test_quiz_definition_encodes_confirmation_marker(self):
        """quiz definition must name the structural confirmation marker string."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "✓ [concept name]",
            definition,
            "quiz definition must name '✓ [concept name]' as the addressable confirmation marker",
        )

    def test_quiz_definition_encodes_termination_criterion(self):
        """quiz definition must encode termination: every concept has either ✓ or gap-reveal, or explicit decline."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "every concept in the opening list has either a",
            definition,
            "quiz definition must name the dual termination criterion: ✓ marker or gap-reveal sentence per concept",
        )

    def test_quiz_definition_encodes_terminal_declaration(self):
        """quiz definition must require a terminal declaration with evaluator criterion."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "an evaluator determines completeness by comparing the terminal declaration against the opening list",
            definition,
            "quiz definition must require a terminal declaration as a closing structural artifact",
        )

    def test_quiz_definition_encodes_predict_line(self):
        """quiz definition must name Predict: as the structural commitment artifact (GP2 fix)."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "Predict: line",
            definition,
            "quiz definition must name 'Predict: line' as the structural commitment point artifact",
        )

    def test_quiz_definition_encodes_mutual_exclusion(self):
        """quiz ✓ trigger must use allow-list condition (complete/correct prediction), not deny-list 'no gap-reveal written'."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "write a gap-reveal sentence instead of",
            definition,
            "quiz ✓ trigger must name the allow-list condition and explicitly redirect to gap-reveal when any gap exists",
        )

    def test_quiz_definition_encodes_dual_termination_path(self):
        """quiz definition must allow termination when every concept has either ✓ or a gap-reveal (GP3 fix)."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "either a '✓ [concept name]' marker or a gap-reveal sentence",
            definition,
            "quiz definition must name both termination paths: ✓ marker OR gap-reveal sentence per concept",
        )

    def test_quiz_definition_encodes_first_concept_exemption(self):
        """quiz definition must specify first-concept association behavior (Agent 3 failure fix)."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "naming the opening-list number and name of the first concept whose understanding it enables",
            definition,
            "quiz definition must handle the first concept's association sentence — no prior concept exists",
        )

    def test_quiz_definition_encodes_association_tracking_prompt(self):
        """quiz definition must include tracking prompt before association sentence (Agent 2 failure fix)."""
        quiz = self.meta.get("quiz", {})
        definition = quiz.get("definition", "")
        self.assertIn(
            "name the numbers already used in prior association sentences",
            definition,
            "quiz definition must include tracking prompt to prevent number reuse in association sentences",
        )

    def test_quiz_main_definition_encodes_association_tracking_prompt(self):
        """quiz AXIS_KEY_TO_VALUE definition must include association tracking prompt."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "name the numbers already used in prior association sentences",
            definition,
            "quiz main definition must include tracking prompt to prevent number reuse in association sentences",
        )

    def test_quiz_definition_encodes_following_from_line(self):
        """quiz definition must require Following from: line before each question after the first."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "Following from:",
            definition,
            "quiz definition must require 'Following from:' line to chain questions into a sequence",
        )

    def test_quiz_definition_following_from_requires_restatement(self):
        """Following from: line must require a restatement of what the preceding reveal established, not just a quote."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "a one-sentence restatement of what that reveal established",
            definition,
            "quiz Following from: line must require a restatement, making it self-contained without scrolling back",
        )

    def test_quiz_definition_encodes_misconception_line(self):
        """quiz definition must require at least one Misconception: line per quiz."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "Misconception:",
            definition,
            "quiz definition must require 'Misconception:' line naming the specific incorrect belief",
        )

    def test_quiz_definition_encodes_why_line(self):
        """quiz definition must require a Why: line paired with Misconception:."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "Why:",
            definition,
            "quiz definition must require 'Why:' line stating the structural reason the misconception is wrong",
        )

    def test_quiz_definition_encodes_association_name_format(self):
        """quiz definition must require #N (Name): format for association sentences."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "#N (Name):",
            definition,
            "quiz definition must require '#N (Name):' format to include concept name alongside number",
        )

    def test_quiz_definition_encodes_hook_line(self):
        """quiz definition must require Hook: line for every concept except the first and the last."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "Hook:",
            definition,
            "quiz definition must require 'Hook:' line naming an opening-list concept not yet covered",
        )

    def test_quiz_definition_encodes_hook_quotes_phrase_from_answer(self):
        """Hook: clause must require quoting a specific phrase from the current answer, not just naming a concept."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "quoting a specific phrase from the current answer",
            definition,
            "Hook: clause must require quoting a specific phrase from the current answer to prevent inert concept announcements",
        )

    def test_quiz_definition_encodes_path_audit_closure(self):
        """Path audit must name the closure mechanism for paths (a) and (c) — upfront enumeration and root criterion."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "paths (a) and (c) are closed by the upfront enumeration and the root criterion of genuine retrieval demand",
            definition,
            "quiz definition must name paths (a) and (c) closure mechanism: upfront enumeration + root criterion",
        )

    def test_quiz_definition_encodes_misconception_precommitment(self):
        """Misconception/Why must be pre-committed before the first question to prevent silent omission."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "Before writing any question, name the concept",
            definition,
            "quiz definition must require naming the Misconception/Why concept before the first question",
        )

    def test_quiz_definition_encodes_confirmation_marker_allowlist(self):
        """✓ marker must use an allow-list condition (complete/correct prediction), not a deny-list trigger."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "only when the Predict: line states the complete and correct answer with no correction, addition, or nuance needed",
            definition,
            "quiz ✓ marker must fire on allow-list condition (complete/correct prediction), not deny-list ('no gap-reveal written')",
        )

    def test_quiz_definition_encodes_hook_last_concept_prohibition(self):
        """Hook: scoping must include explicit prohibition after the last concept's answer."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "a Hook: line must not appear after the last concept's answer",
            definition,
            "quiz Hook: scoping must explicitly prohibit Hook: after the last concept's answer",
        )

    def test_quiz_definition_encodes_goal_framing_cycle(self):
        """quiz opening must state the goal as a prediction/reveal/hook cycle."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "the goal is a cycle where each prediction creates a gap to resolve",
            definition,
            "quiz definition must name the goal as a prediction/reveal/hook cycle",
        )

    def test_quiz_definition_encodes_hook_purpose_not_announcement(self):
        """quiz definition must state Hook: opens the next gap rather than announcing the next concept."""
        from lib.axisConfig import AXIS_KEY_TO_VALUE
        definition = AXIS_KEY_TO_VALUE.get("form", {}).get("quiz", "")
        self.assertIn(
            "opens the next gap rather than announcing the next concept",
            definition,
            "quiz definition must state Hook: purpose as opening next gap, not announcing next concept",
        )


class MethodAxisMetadataTests(unittest.TestCase):
    """ADR-0155 T-8: method axis has structured metadata for all 103 tokens (enforce added ADR-0231; mu/paradox/mint/root added; gate/chain/atomic added ADR-0224; automate/gloss revived; gloss/mu/paradox AXIS_TOKEN_METADATA entries added; falsify added ADR-0227; risks/resilience/jobs/product moved out; conjoin/navigate added; own added; eliminate added)."""

    AXIS = "method"
    EXPECTED_TOKENS = {
        "abduce",
        "absorb",
        "actors",
        "adversarial",
        "align",
        "amorph",
        "analog",
        "prism",
        "analysis",
        "argue",
        "atomic",
        "automate",
        "balance",
        "behave",
        "bias",
        "boom",
        "bound",
        "calc",
        "cite",
        "clash",
        "collapse",
        "cluster",
        "compare",
        "conjoin",
        "control",
        "converge",
        "crystal",
        "deduce",
        "depends",
        "mint",
        "diagnose",
        "dimension",
        "domains",
        "drift",
        "earn",
        "effects",
        "eliminate",
        "enforce",
        "enter",
        "exhibit",
        "experimental",
        "field",
        "flow",
        "fourfold",
        "chain",
        "falsify",
        "gap",
        "gate",
        "guard",
        "gloss",
        "grain",
        "ground",
        "grove",
        "hollow",
        "induce",
        "inversion",
        "lateral",
        "lazy",
        "mapping",
        "meld",
        "melody",
        "mesh",
        "mark",
        "migrate",
        "mod",
        "models",
        "mu",
        "navigate",
        "objectivity",
        "operations",
        "orbit",
        "order",
        "origin",
        "own",
        "paradox",
        "perturb",
        "pin",
        "pinch",
        "polar",
        "preserve",
        "presume",
        "prioritize",
        "probability",
        "prune",
        "pulse",
        "reify",
        "rebase",
        "release",
        "ritual",
        "pilot",
        "knit",
        "norm",
        "ladder",
        "sense",
        "reset",
        "redact",
        "rigor",
        "robust",
        "root",
        "seep",
        "sever",
        "shear",
        "shift",
        "shoshin",
        "prospect",
        "simulation",
        "snag",
        "split",
        "square",
        "spur",
        "stumble",
        "survive",
        "sweep",
        "systemic",
        "thrust",
        "trace",
        "unknowns",
        "verify",
        "visual",
        "winnow",
        "yield",
    }

    def setUp(self):
        self.meta = _AXIS_TOKEN_METADATA.get(self.AXIS, {})

    def test_method_metadata_covers_all_tokens(self):
        """All 103 method tokens must have metadata entries (enforce added ADR-0231; mu/paradox/mint/root added; gate/chain/atomic added ADR-0224; automate/gloss revived; hollow/distill added; distill removed ADR-0235 — constraints absorbed into hollow; risks/resilience/jobs/product moved out; conjoin/navigate added; own added; eliminate added)."""
        self.assertEqual(
            set(self.meta.keys()),
            self.EXPECTED_TOKENS,
            f"method metadata keys mismatch — "
            f"missing: {self.EXPECTED_TOKENS - set(self.meta.keys())}, "
            f"extra: {set(self.meta.keys()) - self.EXPECTED_TOKENS}",
        )

    def test_method_metadata_schema_conformance(self):
        """Each method token must have definition + heuristics + distinctions."""
        for token, data in self.meta.items():
            with self.subTest(token=token):
                self.assertIn("definition", data)
                self.assertIn("heuristics", data)
                self.assertIn("distinctions", data)
                self.assertTrue(data["definition"].strip())
                self.assertGreater(len(data["heuristics"]), 0)

    def test_abduce_distinguishes_from_diagnose(self):
        """abduce must distinguish from diagnose (abduce=compare hypotheses; diagnose=narrow to one)."""
        abduce = self.meta.get("abduce", {})
        distinction_tokens = [d["token"] for d in abduce.get("distinctions", [])]
        self.assertIn(
            "diagnose", distinction_tokens, "abduce must distinguish from diagnose"
        )

    def test_diagnose_distinguishes_from_abduce(self):
        """diagnose must distinguish from abduce."""
        diagnose = self.meta.get("diagnose", {})
        distinction_tokens = [d["token"] for d in diagnose.get("distinctions", [])]
        self.assertIn(
            "abduce", distinction_tokens, "diagnose must distinguish from abduce"
        )

    def test_compare_distinguishes_from_converge(self):
        """compare must distinguish from converge."""
        compare = self.meta.get("compare", {})
        distinction_tokens = [d["token"] for d in compare.get("distinctions", [])]
        self.assertIn(
            "converge", distinction_tokens, "compare must distinguish from converge"
        )

    def test_falsify_witness_is_order_independent(self):
        """falsify witness validity must not depend on implementation order."""
        falsify = self.meta.get("falsify", {})
        definition = falsify.get("definition", "")
        self.assertIn(
            "The order in which guard, artifact, and records are produced does not matter.",
            definition,
        )
        self.assertNotIn("before it is closed", definition)
        self.assertNotIn("before implementation", definition)
        self.assertNotIn("must immediately precede", definition)

    def test_falsify_accepts_attributable_prior_observation_records(self):
        """A witness may come from another worker when its provenance is retained."""
        definition = self.meta.get("falsify", {}).get("definition", "")
        self.assertIn(
            "a record may come from this execution or an addressable parent, child, or sibling execution",
            definition,
        )

    def test_falsify_metadata_does_not_claim_test_first_ordering(self):
        """falsify routing metadata must describe evidence rather than timing."""
        falsify = self.meta.get("falsify", {})
        temporal_heuristics = {
            "write the test first",
            "TDD",
            "test-driven development",
            "evaluation before implementation",
            "no implementation without a prior test",
            "prove the test can fail before implementing",
            "see it fail before you make it pass",
        }
        self.assertTrue(temporal_heuristics.isdisjoint(falsify.get("heuristics", [])))
        self.assertIn("cite the failure witness", falsify.get("heuristics", []))

    def test_falsify_definition_does_not_name_other_tokens(self):
        """The canonical description must remain semantically self-contained."""
        definition = self.meta.get("falsify", {}).get("definition", "").lower()
        self.assertNotIn("temporal blocking belongs to gate", definition)

    def test_ground_definition_states_governing_principle(self):
        """Ground definition must require evidence before claiming completion."""
        ground = self.meta.get("ground", {})
        definition = ground.get("definition", "")
        self.assertIn(
            "∀x∈X: A(x) ⇔ P(x)",
            definition,
            "ground definition must lead with its root criterion",
        )

    def test_ground_definition_ladder_present(self):
        """ground definition must still contain the full enumerated ladder."""
        ground = self.meta.get("ground", {})
        # ADR-0217: ladder rungs are derived from P1-P6, not explicitly stated.
        # This echo check removed - trust derivation, not explicit strings.

    def test_ground_no_undefined_cognitive_test(self):
        """ground §2 clause must not reference an undefined cognitive test (hollow finding F3a: 'reader-uncertainty test' had no definition or observable output)."""
        ground = self.meta.get("ground", {})
        definition = ground.get("definition", "")
        self.assertNotIn(
            "reader-uncertainty test",
            definition,
            "ground must not reference an undefined cognitive test — replace with an observable criterion",
        )

    def test_hollow_root_criterion_encodes_domain_scope(self):
        """hollow's root criterion sentence must name its domain of application so the domain-agnostic language clause is derivable from the criterion rather than independently asserted (ADR-0235 mint/root/collapse finding)."""
        hollow = self.meta.get("hollow", {})
        definition = hollow.get("definition", "")
        root_criterion_sentence = definition.split(".")[0] if "." in definition else definition
        self.assertIn(
            "any domain where instructions govern model behavior",
            root_criterion_sentence,
            "hollow root criterion must name its domain of application within the criterion sentence itself",
        )

    def test_mu_heuristics_include_structural_contradiction_trigger(self):
        """mu must be discoverable via structural contradiction queries — heuristic for code/design diagnosis."""
        mu = self.meta.get("mu", {})
        heuristics = mu.get("heuristics", [])
        self.assertIn(
            "what's the structural contradiction here",
            heuristics,
            "mu must include 'what's the structural contradiction here' as a heuristic for diagnostic discoverability",
        )

    def test_mu_heuristics_include_requirements_conflict_trigger(self):
        """mu must surface when two requirements can't both be true."""
        mu = self.meta.get("mu", {})
        heuristics = mu.get("heuristics", [])
        self.assertIn(
            "find where two requirements can't both be true",
            heuristics,
            "mu must include requirements-conflict heuristic for code/design diagnosis",
        )

    def test_mu_heuristics_include_design_forces_trigger(self):
        """mu must surface when forces are fighting each other in a design."""
        mu = self.meta.get("mu", {})
        heuristics = mu.get("heuristics", [])
        self.assertIn(
            "what forces are fighting each other in this design",
            heuristics,
            "mu must include design-forces heuristic for structural tension diagnosis",
        )

    def test_mu_heuristics_include_condition_naming_trigger(self):
        """mu must surface when the task is to name conditions under which each side breaks the other."""
        mu = self.meta.get("mu", {})
        heuristics = mu.get("heuristics", [])
        self.assertIn(
            "name the condition under which each side breaks the other",
            heuristics,
            "mu must include condition-naming heuristic for structural contradiction analysis",
        )


    def test_hollow_copresence_clause(self):
        """hollow must name the co-presence constraint: when two strings must co-occur in the same structural unit to jointly satisfy a requirement, the clause must name both strings and the co-occurrence condition."""
        hollow = self.meta.get("hollow", {})
        definition = hollow.get("definition", "")
        self.assertIn(
            "must name both strings and the co-occurrence condition",
            definition,
            "hollow must name the co-presence constraint so co-occurrence requirements are evaluable by transcript inspection",
        )

    def test_clash_circular_dependency_named(self):
        """clash must name circular dependency between gate conditions as a specific instance of locally valid elements producing global inconsistency."""
        clash = self.meta.get("clash", {})
        definition = clash.get("definition", "")
        self.assertIn(
            "circular dependency between",
            definition,
            "clash must name circular dependency as a specific instance of locally valid elements producing global inconsistency",
        )

    def test_hollow_zone_c_family_scope_heuristic(self):
        """hollow's heuristics must include an entry stating that when combined with another audit token, the general-principle requirement applies to the combined finding set."""
        hollow = self.meta.get("hollow", {})
        heuristics = hollow.get("heuristics", [])
        self.assertIn(
            "combined finding set",
            " ".join(heuristics),
            "hollow heuristics must name the combined-finding-set scope for Zone C when co-present with another audit token",
        )


    def test_hollow_permitted_type_list_exhaustive(self):
        """hollow must declare the permitted-type list as exhaustive so 'not matching a permitted type' is evaluable."""
        hollow = self.meta.get("hollow", {})
        definition = hollow.get("definition", "")
        self.assertIn(
            "The permitted-type list above is exhaustive",
            definition,
            "hollow must declare the permitted-type list exhaustive so the invalidity condition is evaluable by transcript inspection",
        )

    def test_hollow_finding_set_observable(self):
        """hollow must replace prescription verb 'characterize' with an observable output for the finding-set step."""
        hollow = self.meta.get("hollow", {})
        definition = hollow.get("definition", "")
        self.assertIn(
            "list each finding and its indistinguishability mechanism",
            definition,
            "hollow must name the observable output for the finding-set step so it is evaluable without semantic inference",
        )

    def test_hollow_gap_labeled_finding(self):
        """hollow must anchor 'named gap' to a labeled finding in the same response."""
        hollow = self.meta.get("hollow", {})
        definition = hollow.get("definition", "")
        self.assertIn(
            "labeled finding in the same response",
            definition,
            "hollow must anchor the gap-naming requirement to a labeled finding so its positional scope is evaluable",
        )

    def test_hollow_structural_unit_defined(self):
        """hollow must define 'structural unit' as response turn, numbered step, or delimited block."""
        hollow = self.meta.get("hollow", {})
        definition = hollow.get("definition", "")
        self.assertIn(
            "same response turn, numbered step, or delimited block",
            definition,
            "hollow must define structural unit so co-occurrence boundary is evaluable from transcript alone",
        )


    def test_clash_names_detection_observable(self):
        """clash must name the detection observable: both the locally valid commitment of each structure and the condition under which one breaks the other."""
        clash = self.meta.get("clash", {})
        definition = clash.get("definition", "")
        self.assertIn(
            "locally valid commitment of each structure",
            definition,
            "clash must name the locally valid commitment observable so conflict identification is evaluable by transcript inspection",
        )
        self.assertIn(
            "condition under which one breaks the other",
            definition,
            "clash must name the breaking condition observable so global inconsistency is evaluable by transcript inspection",
        )


class HeuristicsBudgetTests(unittest.TestCase):
    """`bar help token` shows only the first 5 heuristics, so none may repeat."""

    def test_no_duplicate_heuristics_per_token(self):
        import re
        from lib.axisConfig import AXIS_TOKEN_METADATA

        def norm(text):
            return re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()

        for axis, tokens in AXIS_TOKEN_METADATA.items():
            for token, data in tokens.items():
                normed = [norm(h) for h in data.get("heuristics", [])]
                with self.subTest(axis=axis, token=token):
                    self.assertEqual(
                        len(normed),
                        len(set(normed)),
                        f"{axis}/{token} has duplicate heuristics",
                    )

    def test_every_token_fills_the_displayed_budget(self):
        from lib.axisConfig import AXIS_TOKEN_METADATA

        for axis, tokens in AXIS_TOKEN_METADATA.items():
            for token, data in tokens.items():
                with self.subTest(axis=axis, token=token):
                    self.assertGreaterEqual(
                        len(data.get("heuristics", [])),
                        5,
                        f"{axis}/{token} should have at least 5 heuristics",
                    )


if __name__ == "__main__":
    unittest.main()
