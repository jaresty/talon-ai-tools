import unittest

try:
    from bootstrap import bootstrap
except ModuleNotFoundError:  # Talon runtime
    bootstrap = None
else:
    bootstrap()

if bootstrap is not None:
    from talon_user.lib import metaPromptConfig as mpc

    class TokenLoadingPredicateTests(unittest.TestCase):
        def test_part_loaded_is_stated_as_a_predicate(self) -> None:
            self.assertIn(
                "A part p of a definition is loaded ⇔ some tool result after this build contains p as `bar` printed it",
                mpc.TOKEN_LOADING,
            )

        def test_definition_loaded_is_all_parts(self) -> None:
            self.assertIn("A definition is loaded ⇔ all its parts are.", mpc.TOKEN_LOADING)

        def test_old_procedural_wording_is_gone(self) -> None:
            self.assertNotIn("If a result lacks either line for a part", mpc.TOKEN_LOADING)

        def test_predicate_form_is_shorter(self) -> None:
            self.assertLess(len(mpc.TOKEN_LOADING), 1500)

        def test_whole_part_counts_when_others_in_result_were_cut(self) -> None:
            self.assertIn(
                "a part that arrived whole still counts when other parts in the same result were cut",
                mpc.TOKEN_LOADING,
            )

        def test_embed_page_predicate_names_pages_after_the_first(self) -> None:
            self.assertIn(
                "A page after the first is loaded when one tool result contains both its first line, `--- Page N of M begins ---`",
                mpc.EMBED_LOADING,
            )
