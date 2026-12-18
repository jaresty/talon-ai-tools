package barcli

import (
	"encoding/json"
	"reflect"
	"strings"
	"testing"
)

// buildJoined builds tokens and renders with embedded definitions.
func buildJoined(t *testing.T, tokens ...string) (*BuildResult, string) {
	t.Helper()
	g := loadCompletionGrammar(t)
	result, err := Build(g, tokens)
	if err != nil {
		t.Fatalf("Build(%v): %v", tokens, err)
	}
	result.EmbedDefinitions = true
	return result, RenderPlainText(result)
}

// P1: a+b on one multi-token axis is one token, listed once with concatenated kanji.
func TestJoinedTokenIsOneEntry(t *testing.T) {
	g := loadCompletionGrammar(t)
	result, rendered := buildJoined(t, "probe", "fail+time")
	if got := result.Axes.Scope; len(got) != 1 || got[0] != "fail+time" {
		t.Fatalf("expected Axes.Scope [fail+time], got %v", got)
	}
	want := "- scope = fail+time " + g.AxisKanji("scope", "fail") + g.AxisKanji("scope", "time") + "\n"
	if strings.Count(rendered, want) != 1 {
		t.Fatalf("expected one TOKENS line %q, got:\n%s", want, rendered)
	}
	if strings.Contains(rendered, "- scope = fail ") || strings.Contains(rendered, "- scope = time ") {
		t.Fatalf("expected parts not listed separately, got:\n%s", rendered)
	}
}

// P2: one definition, parts tacked in order with ", together with ".
func TestJoinedTokenDefinitionTacksPartsInOrder(t *testing.T) {
	g := loadCompletionGrammar(t)
	_, rendered := buildJoined(t, "probe", "time+fail")
	a := strings.TrimSuffix(strings.TrimSpace(g.AxisDescription("scope", "time")), ".")
	b := strings.TrimSpace(g.AxisDescription("scope", "fail"))
	b = strings.ToLower(b[:1]) + b[1:]
	want := "- scope (time+fail): " + a + ", together with " + b + "\n"
	if strings.Count(rendered, want) != 1 {
		t.Fatalf("expected one definition line %q, got:\n%s", want, rendered)
	}
	if strings.Contains(rendered, "- scope (fail):") || strings.Contains(rendered, "- scope (time):") {
		t.Fatalf("expected no separate part definitions, got:\n%s", rendered)
	}
}

// P3: the join sentence appears in AXES only when a joined token is present.
func TestJoinInteractionOnlyWithJoinedToken(t *testing.T) {
	g := loadCompletionGrammar(t)
	sentence := strings.TrimSpace(g.JoinInteraction)
	if sentence == "" {
		t.Fatalf("expected grammar join_interaction to be populated")
	}
	_, joined := buildJoined(t, "probe", "fail+time")
	axes := joined[strings.Index(joined, sectionAxes):strings.Index(joined, sectionTokens)]
	if !strings.Contains(axes, "Tokens combine by precedence") || !strings.Contains(axes, sentence) ||
		strings.Index(axes, sentence) < strings.Index(axes, "Tokens combine by precedence") {
		t.Fatalf("expected join sentence after the precedence paragraph in AXES, got:\n%s", axes)
	}
	_, plain := buildJoined(t, "probe", "fail", "time")
	if strings.Contains(plain, sentence) {
		t.Fatalf("expected no join sentence without a joined token, got:\n%s", plain)
	}
}

// P4: cross-axis, unknown-part, and single-token-axis joins are errors.
func TestJoinedTokenErrors(t *testing.T) {
	g := loadCompletionGrammar(t)
	for _, tok := range []string{"fail+ground", "fail+nosuchtoken", "full+gist"} {
		if _, err := Build(g, []string{"probe", tok}); err == nil {
			t.Fatalf("expected error for %q", tok)
		}
	}
}

// P5: spellings that resolved before (hyphenated multi-word slugs) are unchanged.
func TestHyphenSlugStillResolves(t *testing.T) {
	result, _ := buildJoined(t, "probe", "fly-rog")
	if result.Axes.Directional != "fly rog" {
		t.Fatalf("expected directional 'fly rog', got %q", result.Axes.Directional)
	}
}

// P7: a joined token's parts count as present for composition rules.
func TestJoinedTokenPartsTriggerCompositions(t *testing.T) {
	g := loadCompletionGrammar(t)
	separate, err := Build(g, []string{"make", "ground", "falsify"})
	if err != nil {
		t.Fatalf("Build separate: %v", err)
	}
	if len(separate.ActiveCompositions) == 0 {
		t.Fatalf("expected ground+falsify composition when written separately")
	}
	joined, err := Build(g, []string{"make", "ground+falsify"})
	if err != nil {
		t.Fatalf("Build joined: %v", err)
	}
	if !reflect.DeepEqual(joined.ActiveCompositions, separate.ActiveCompositions) {
		t.Fatalf("expected compositions %v, got %v", separate.ActiveCompositions, joined.ActiveCompositions)
	}
}

// A saved and restored build (embed paging) renders the joined token identically.
func TestJoinedTokenSurvivesStateRoundTrip(t *testing.T) {
	result, rendered := buildJoined(t, "make", "ground+falsify")
	data, err := json.Marshal(result)
	if err != nil {
		t.Fatalf("marshal: %v", err)
	}
	var restored BuildResult
	if err := json.Unmarshal(data, &restored); err != nil {
		t.Fatalf("unmarshal: %v", err)
	}
	restored.EmbedDefinitions = true
	restored.TokenLoading, restored.EmbedLoading, restored.CompositionLoading = result.TokenLoading, result.EmbedLoading, result.CompositionLoading
	if got := RenderPlainText(&restored); got != rendered {
		t.Fatalf("restored render differs.\nwant:\n%s\ngot:\n%s", rendered, got)
	}
}

// P8: bar step a+b prints the joined lens with build's tacked definition and the join sentence.
func TestStepJoinedToken(t *testing.T) {
	g := sharedStepGrammar(t)
	result, err := Build(g, []string{"probe", "fail+time"})
	if err != nil {
		t.Fatalf("Build: %v", err)
	}
	exit, out, errOut := stepWith(t, "fail+time")
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d; stderr: %s", exit, errOut)
	}
	if !strings.Contains(out, "take the fail+time lens (scope)") {
		t.Fatalf("expected joined lens header, got: %s", out)
	}
	var desc string
	for _, c := range result.HydratedConstraints {
		if c.Token == "fail+time" {
			desc = c.Description
		}
	}
	if desc == "" || !strings.Contains(out, desc) {
		t.Fatalf("expected build's joined definition %q, got: %s", desc, out)
	}
	if !strings.Contains(out, strings.TrimSpace(g.JoinInteraction)) {
		t.Fatalf("expected join sentence, got: %s", out)
	}
}

// P9: invalid joins fail in bar step.
func TestStepJoinedTokenErrors(t *testing.T) {
	for _, tok := range []string{"fail+ground", "fail+nosuchtoken", "full+gist"} {
		if exit, _, _ := stepWith(t, tok); exit == 0 {
			t.Fatalf("expected non-zero exit for %q", tok)
		}
	}
}

// P15: without --embed, a joined token's line points to bar help token with each part.
func TestJoinedTokenLinePointsToPartHelp(t *testing.T) {
	g := loadCompletionGrammar(t)
	result, err := Build(g, []string{"probe", "fail+time"})
	if err != nil {
		t.Fatalf("Build: %v", err)
	}
	rendered := RenderPlainText(result)
	if !strings.Contains(rendered, "→ bar help token fail time\n") {
		t.Fatalf("expected pointer to bar help token fail time, got:\n%s", rendered)
	}
}
