package barcli

import (
	"strings"
	"testing"
)

// Guards for the opt-in --embed mode of `bar build`. Each test is tagged with the
// retained Ground property it observes.
//
//	[1] no selector: output is today's output (placeholders and fetch hints)
//	[2] --embed or BAR_EMBED=1: every active token's description appears verbatim
//	[3] --embed or BAR_EMBED=1: every active composition's prose appears verbatim
//	[4] --embed or BAR_EMBED=1: no `bar help token` / `bar help composition` fetch instruction remains

// embedCraftArgs is the craft pack plus a large form token, so the build spans more than one page.
var embedCraftArgs = []string{"make", "witness", "ground", "gate", "falsify", "atomic", "quiz"}

func embedBuildArgs(extra ...string) []string {
	args := append([]string{"build"}, embedCraftArgs...)
	return append(args, extra...)
}

func embedCraftResult(t *testing.T) *BuildResult {
	t.Helper()
	g := loadCompletionGrammar(t)
	result, cliErr := Build(g, embedCraftArgs)
	if cliErr != nil {
		t.Fatalf("Build: %v", cliErr)
	}
	return result
}

// embedSelectors are the states in which embedded mode is selected (X_on).
var embedSelectors = []string{"flag", "env"}

// runEmbedBuild runs the craft-pack build in the given selector state and returns
// every page's block text concatenated (headers, markers and footers stripped); "" selects nothing and returns the single output.
func runEmbedBuild(t *testing.T, selector string) string {
	t.Helper()
	if selector == "" {
		t.Setenv("BAR_EMBED", "")
		t.Setenv("BAR_CONFIG_DIR", t.TempDir())
		return runCommandArgs(t, append(embedBuildArgs(), "--fetch"))
	}
	pages, _ := embedPagesFor(t, selector)
	joined, _ := joinStripped(pages)
	return joined
}

// [1] TestEmbedAbsentKeepsFetchHintOutput: with --fetch the prompt keeps the
// placeholder model: fetch hints, the loading instruction, and no inline definitions.
func TestEmbedAbsentKeepsFetchHintOutput(t *testing.T) {
	out := runEmbedBuild(t, "")
	for _, want := range []string{
		"→ bar help token witness",
		"→ bar help composition ground+falsify",
		"Look up the definition of each token",
	} {
		if !strings.Contains(out, want) {
			t.Errorf("flag absent: output must keep %q, got:\n%s", want, out)
		}
	}
	if strings.Contains(out, sectionTokenDefinitions) {
		t.Errorf("flag absent: output must not carry %q", sectionTokenDefinitions)
	}
	result := embedCraftResult(t)
	for _, c := range result.HydratedConstraints {
		if d := strings.TrimSpace(c.Description); d != "" && strings.Contains(out, d) {
			t.Errorf("flag absent: description of %q must not appear inline", c.Token)
		}
	}
}

// [2] TestEmbedInlinesEveryTokenDefinition: with --embed every active constraint
// token's description appears verbatim.
func TestEmbedInlinesEveryTokenDefinition(t *testing.T) {
	result := embedCraftResult(t)
	if len(result.HydratedConstraints) < 5 {
		t.Fatalf("fixture must activate at least five constraint tokens, got %d", len(result.HydratedConstraints))
	}
	for _, sel := range embedSelectors {
		out := runEmbedBuild(t, sel)
		for _, c := range result.HydratedConstraints {
			d := strings.TrimSpace(c.Description)
			if d == "" {
				continue
			}
			if !strings.Contains(out, d) {
				t.Errorf("%s: description of %q must appear verbatim", sel, c.Token)
			}
		}
	}
}

// [2] TestEmbedInlinesPersonaDefinition: persona tokens are active tokens too.
func TestEmbedInlinesPersonaDefinition(t *testing.T) {
	result := &BuildResult{
		Task:             "make something",
		EmbedDefinitions: true,
		HydratedPersona: []HydratedPromptlet{
			{Axis: "voice", Token: "as teacher", Description: "Explains patiently, step by step."},
		},
	}
	out := RenderPlainText(result)
	if !strings.Contains(out, "Explains patiently, step by step.") {
		t.Errorf("--embed: persona description must appear verbatim, got:\n%s", out)
	}
}

// [3] TestEmbedInlinesEveryCompositionProse: with --embed every active
// composition's prose appears verbatim.
func TestEmbedInlinesEveryCompositionProse(t *testing.T) {
	result := embedCraftResult(t)
	if len(result.ActiveCompositions) < 3 {
		t.Fatalf("fixture must activate at least three compositions, got %d", len(result.ActiveCompositions))
	}
	for _, sel := range embedSelectors {
		out := runEmbedBuild(t, sel)
		for _, c := range result.ActiveCompositions {
			p := strings.TrimSpace(c.Prose)
			if p == "" {
				continue
			}
			if !strings.Contains(out, p) {
				t.Errorf("%s: prose of composition %q must appear verbatim", sel, c.Name)
			}
		}
	}
}

// [4] TestEmbedLeavesNoFetchHints: with --embed nothing is left to fetch.
func TestEmbedLeavesNoFetchHints(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		out := strings.Join(pages, "\n")
		for _, banned := range []string{"bar help token", "bar help composition"} {
			if strings.Contains(out, banned) {
				t.Errorf("%s: output must not contain %q", sel, banned)
			}
		}
	}
}

// [5] TestEmbedInlinesConflictNote: with --embed a token's cross-axis conflict
// note appears verbatim with its definition.
func TestEmbedInlinesConflictNote(t *testing.T) {
	result := &BuildResult{
		Task:             "make something",
		EmbedDefinitions: true,
		HydratedConstraints: []HydratedPromptlet{
			{Axis: "method", Token: "deep", Kanji: "深", Description: "Goes deep.", ConflictNote: "Conflicts with shallow when both are active."},
			{Axis: "completeness", Token: "full", Kanji: "全", Description: "Covers everything.", ConflictNote: "Overridden by max when both are active."},
			{Axis: "scope", Token: "focus", Description: "Stays narrow."},
		},
	}
	out := RenderPlainText(result)
	for _, note := range []string{"Conflicts with shallow when both are active.", "Overridden by max when both are active."} {
		if !strings.Contains(out, note) {
			t.Errorf("--embed: conflict note %q must appear verbatim, got:\n%s", note, out)
		}
	}
}
