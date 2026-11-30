package barcli

import (
	"bytes"
	"io/fs"
	"os"
	"regexp"
	"strings"
	"testing"
)

// renderLLMHelpAllSections renders every named section into one buffer.
// Use this in tests that verify content exists somewhere in the reference,
// not in tests that verify bar help llm (no args) is a navigation endpoint.
func renderLLMHelpAllSections(buf *bytes.Buffer, grammar *Grammar) {
	for _, section := range []string{"quickstart", "architecture", "cheatsheet", "tokens", "persona", "rules", "patterns", "starter", "heuristics", "advanced", "automation", "sequences", "metadata"} {
		renderLLMHelp(buf, grammar, section, false)
	}
}

func TestLLMHelpUsesTaskTerminology(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)

	output := buf.String()

	// "static prompt" should not appear anywhere in LLM help output
	if strings.Contains(strings.ToLower(output), "static prompt") {
		// Find the offending line for a helpful error message
		for i, line := range strings.Split(output, "\n") {
			if strings.Contains(strings.ToLower(line), "static prompt") {
				t.Errorf("line %d contains 'static prompt': %s", i+1, strings.TrimSpace(line))
			}
		}
	}

	// Key sections should use "task" terminology
	if !strings.Contains(output, "Tasks") {
		t.Error("expected LLM help to contain 'Tasks' heading")
	}
	if !strings.Contains(output, "task is required") {
		t.Error("expected LLM help error example to say 'task is required'")
	}
}

func TestEmbeddedSkillsUseSubjectFlag(t *testing.T) {
	promptCount := 0
	addendumMentioned := false

	err := fs.WalkDir(embeddedSkills, "skills", func(path string, d fs.DirEntry, err error) error {
		if err != nil || d.IsDir() || !strings.HasSuffix(path, ".md") {
			return err
		}
		data, readErr := fs.ReadFile(embeddedSkills, path)
		if readErr != nil {
			t.Fatalf("failed to read %s: %v", path, readErr)
		}
		content := string(data)
		for i, line := range strings.Split(content, "\n") {
			// --prompt flag must not appear in skill files
			if strings.Contains(line, "--prompt") {
				t.Errorf("%s:%d uses removed --prompt flag: %s", path, i+1, strings.TrimSpace(line))
				promptCount++
			}
		}
		if strings.Contains(content, "--addendum") {
			addendumMentioned = true
		}
		return nil
	})
	if err != nil {
		t.Fatalf("failed to walk embedded skills: %v", err)
	}
	if !addendumMentioned {
		t.Error("no embedded skill file mentions --addendum; at least one skill should document addendum usage")
	}
}

// TestLLMHelpUsagePatternsTokensExist verifies that all tokens referenced in
// hardcoded Usage Patterns actually exist in the grammar. This prevents drift
// when tokens are renamed or removed from axisConfig.py.
// Related: TestLLMHelpHeuristicsTokensExist validates the heuristics section.
func TestLLMHelpUsagePatternsTokensExist(t *testing.T) {
	grammar := loadCompletionGrammar(t)

	// Build set of known tokens
	knownTokens := make(map[string]bool)
	for _, tokenDefs := range grammar.Axes.Definitions {
		for token := range tokenDefs {
			if !strings.Contains(token, " ") {
				knownTokens[token] = true
			}
		}
	}
	for token := range grammar.Static.Descriptions {
		knownTokens[token] = true
	}

	for _, pattern := range grammar.Patterns {
		for _, tokens := range pattern.Tokens {
			for _, token := range tokens {
				if !knownTokens[token] {
					t.Errorf("Pattern %q references unknown token %q — update USAGE_PATTERNS in axisConfig.py", pattern.Title, token)
				}
			}
		}
	}
}

// TestLLMHelpHeuristicsTokensExist verifies that every token name cited in the
// Token Selection Heuristics section of bar help llm is a recognized token in
// the current grammar. This prevents stale references (e.g. deprecated tokens
// or phantom names) from silently persisting in the heuristics.
// SYNC: When modifying renderTokenSelectionHeuristics, ensure all mentioned
// tokens exist in axisConfig.py. This test validates the synchronization.
func TestLLMHelpHeuristicsTokensExist(t *testing.T) {
	grammar := loadCompletionGrammar(t)

	// Build a set of all known tokens across all axes.
	// Multi-word tokens (e.g. "fly rog") are stored with spaces in the grammar but referenced
	// with hyphens in help text (e.g. "fly-rog"). Register both forms so CROSS_AXIS_COMPOSITION
	// cautionary entries that use hyphenated compound-directional slugs pass validation.
	knownTokens := make(map[string]bool)
	for _, tokenDefs := range grammar.Axes.Definitions {
		for token := range tokenDefs {
			knownTokens[token] = true
			if strings.Contains(token, " ") {
				knownTokens[strings.ReplaceAll(token, " ", "-")] = true
			}
		}
	}
	for token := range grammar.Static.Descriptions {
		knownTokens[token] = true
	}
	// Include persona tokens (tone, voice, audience, intent, presets) so that
	// CROSS_AXIS_COMPOSITION entries referencing persona tokens (e.g. formally) pass.
	for _, tokenList := range grammar.Persona.Axes {
		for _, token := range tokenList {
			knownTokens[token] = true
		}
	}
	for tokenName := range grammar.Persona.Presets {
		knownTokens[tokenName] = true
	}
	for _, tokenList := range grammar.Persona.Intent.AxisTokens {
		for _, token := range tokenList {
			knownTokens[token] = true
		}
	}

	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	// Extract the heuristics section only.
	heuristicsStart := strings.Index(output, "## Token Selection Heuristics")
	heuristicsEnd := strings.Index(output, "## Advanced Features")
	if heuristicsStart == -1 || heuristicsEnd == -1 {
		t.Fatal("could not locate Token Selection Heuristics section in bar help llm output")
	}
	heuristics := output[heuristicsStart:heuristicsEnd]

	// Extract all backtick-quoted tokens. Skip CLI flags (--*), commands
	// (bar ...), and key=value overrides (*=*).
	backtickRe := regexp.MustCompile("`([^`]+)`")
	matches := backtickRe.FindAllStringSubmatch(heuristics, -1)
	for _, m := range matches {
		token := m[1]
		if strings.HasPrefix(token, "--") ||
			strings.HasPrefix(token, "bar ") ||
			strings.Contains(token, "=") ||
			strings.Contains(token, " ") {
			continue
		}
		if !knownTokens[token] {
			t.Errorf("heuristics references unknown token %q — update help_llm.go to use a current token name", token)
		}
	}
}

// TestLLMHelpIncompatibilitiesPopulated verifies that the § Incompatibilities
// section in bar help llm is not empty and contains the documented conflict
// categories: output-exclusive channel conflicts, codetour/gherkin
// task-affinity restrictions. Note: make+rewrite conflict was retired with
// the rewrite form in ADR 0085-Cycle-2.
func TestLLMHelpIncompatibilitiesPopulated(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	incompStart := strings.Index(output, "### Incompatibilities")
	if incompStart == -1 {
		t.Fatal("could not locate ### Incompatibilities section in bar help llm output")
	}
	// Advance past the heading to capture section body.
	sectionStart := incompStart + len("### Incompatibilities")
	// Find the next heading to bound the section.
	sectionEnd := strings.Index(output[sectionStart:], "\n##")
	var incompatibilities string
	if sectionEnd == -1 {
		incompatibilities = output[sectionStart:]
	} else {
		incompatibilities = output[sectionStart : sectionStart+sectionEnd]
	}

	checks := []struct {
		description string
		contains    string
	}{
		{"format-shaping channel conflict rule", "format-shaping channel"},
		{"codetour task-affinity restriction", "codetour"},
		{"gherkin task-affinity restriction", "gherkin"},
		// rewrite form was retired per ADR 0085-Cycle-2
	}
	for _, c := range checks {
		if !strings.Contains(incompatibilities, c.contains) {
			t.Errorf("§ Incompatibilities missing %s (expected to contain %q)", c.description, c.contains)
		}
	}
}

// TestLLMHelpADR0112D1 verifies ADR-0112 D1 decisions are reflected in bar help llm output:
//   - prose-output-form conflict guidance present in § Choosing Channel (CROSS_AXIS_COMPOSITION,
//     ADR-0148/ADR-0147 migration from AXIS_KEY_TO_GUIDANCE prose to structured data)
func TestLLMHelpADR0112D1(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	// recipe+codetour and questions+gherkin conflicts migrated from AXIS_KEY_TO_GUIDANCE prose
	// to CROSS_AXIS_COMPOSITION structured data (ADR-0147/0148 Phase 1). They now render in
	// § Choosing Channel rather than § Token Guidance.
	choosingChannelStart := strings.Index(output, "### Choosing Channel")
	if choosingChannelStart == -1 {
		t.Fatal("ADR-0112 D1: could not locate ### Choosing Channel section")
	}
	sectionEnd := strings.Index(output[choosingChannelStart:], "\n##")
	var choosingChannel string
	if sectionEnd == -1 {
		choosingChannel = output[choosingChannelStart:]
	} else {
		choosingChannel = output[choosingChannelStart : choosingChannelStart+sectionEnd]
	}

	checks := []struct {
		description string
		contains    string
	}{
		{"recipe form entry present", "recipe"},
		{"recipe conflict with codetour mentioned", "codetour"},
		{"questions form entry present", "questions"},
		{"questions conflict with gherkin mentioned", "gherkin"},
	}
	for _, c := range checks {
		if !strings.Contains(choosingChannel, c.contains) {
			t.Errorf("ADR-0112 D1: § Choosing Channel missing %s (expected to contain %q)", c.description, c.contains)
		}
	}
}

// TestChoosingChannelFormEntriesRendered verifies that form tokens with cross-axis channel
// data render as top-level bold entries in § Choosing Channel (CROSS_AXIS_COMPOSITION form axis).
// Each form token should appear as **`token`** (form): with natural channel and cautionary entries.
func TestChoosingChannelFormEntriesRendered(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	choosingChannelStart := strings.Index(output, "### Choosing Channel")
	if choosingChannelStart == -1 {
		t.Fatal("could not locate ### Choosing Channel section")
	}
	sectionEnd := strings.Index(output[choosingChannelStart:], "\n##")
	var choosingChannel string
	if sectionEnd == -1 {
		choosingChannel = output[choosingChannelStart:]
	} else {
		choosingChannel = output[choosingChannelStart : choosingChannelStart+sectionEnd]
	}

	// Each form entry added in ADR-0147/0148 extension must appear as a top-level bold heading
	// so token selection guidance is discoverable by LLM consumers.
	formTokens := []string{"case", "contextualise", "faq", "log", "questions", "recipe", "socratic", "spike"}
	for _, tok := range formTokens {
		heading := "**`" + tok + "`** (form):"
		if !strings.Contains(choosingChannel, heading) {
			t.Errorf("§ Choosing Channel missing top-level form entry %q", heading)
		}
	}
}

// TestLLMHelpADR0112D3 verifies ADR-0112 D3: tone/channel register conflict note is
// discoverable in bar help llm. Updated by ADR-0156 T-8: the formally+channel conflict
// now lives in CROSS_AXIS_COMPOSITION (§ Choosing Channel) rather than Persona Guidance.
func TestLLMHelpADR0112D3(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	// Persona Guidance section must still reference tone axis tokens (via structured metadata heuristics)
	personaGuidanceStart := strings.Index(output, "**Persona Guidance:**")
	if personaGuidanceStart == -1 {
		t.Fatal("could not locate **Persona Guidance:** section")
	}
	sectionStart := personaGuidanceStart + len("**Persona Guidance:**")
	sectionEnd := strings.Index(output[sectionStart:], "\n##")
	var personaGuidance string
	if sectionEnd == -1 {
		personaGuidance = output[sectionStart:]
	} else {
		personaGuidance = output[sectionStart : sectionStart+sectionEnd]
	}
	if !strings.Contains(personaGuidance, "Tone") {
		t.Error("ADR-0112 D3: § Persona Guidance must reference Tone axis")
	}
	if !strings.Contains(personaGuidance, "formally") {
		t.Error("ADR-0112 D3: § Persona Guidance must reference formally tone token")
	}

	// formally+channel register conflict (slack/sync/remote) now lives in § Choosing Channel
	// via CROSS_AXIS_COMPOSITION (ADR-0156 T-8 migration from PERSONA_KEY_TO_GUIDANCE).
	choosingChannelStart := strings.Index(output, "### Choosing Channel")
	if choosingChannelStart == -1 {
		t.Fatal("could not locate ### Choosing Channel section")
	}
	choosingChannel := output[choosingChannelStart:]
	if !strings.Contains(choosingChannel, "slack") {
		t.Error("ADR-0112 D3: § Choosing Channel must mention slack in formally tone cautionary entry")
	}
}

// TestLLMHelpPersonaUseWhen verifies ADR-0133 persona discoverability hints are rendered
// in bar help llm. Updated by ADR-0156 T-8: columns are now Heuristics+Distinctions
// (sourced from PersonaMetadataFor) rather than the legacy "When to use" column.
func TestLLMHelpPersonaUseWhen(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	// Locate the Persona System section
	personaStart := strings.Index(output, "## Persona System")
	if personaStart == -1 {
		t.Fatal("could not locate ## Persona System section in bar help llm output")
	}
	personaSection := output[personaStart:]

	// Preset table must have "Heuristics" column header (ADR-0156 T-8 replaces "When to use")
	if !strings.Contains(personaSection, "Heuristics") {
		t.Error("ADR-0133/ADR-0156: Persona System section missing 'Heuristics' column header in preset table")
	}

	// Key presets must have heuristic content (ADR-0133 content preserved in structured metadata)
	checks := []struct {
		preset   string
		contains string
	}{
		{"peer_engineer_explanation heuristics present", "engineer to engineer"},
		{"executive_brief heuristics present", "executive summary"},
		{"teach_junior_dev heuristics present", "junior"},
		{"stakeholder_facilitator heuristics present", "stakeholder"},
	}
	for _, c := range checks {
		if !strings.Contains(personaSection, c.contains) {
			t.Errorf("ADR-0133: Persona System section missing %s (expected to contain %q)", c.preset, c.contains)
		}
	}

	// Audience token table must have heuristic content for to-managers
	if !strings.Contains(personaSection, "outcome-focused for leadership") {
		t.Error("ADR-0133: Persona System section missing to-managers heuristic hint")
	}
}

// TestHelpLLMPersonaTablesUseStructuredMetadata specifies T-8: persona token tables in
// bar help llm must render Heuristics and Distinctions columns sourced from
// PersonaMetadataFor() rather than the legacy PersonaUseWhen()/PersonaGuidance() flat
// columns (ADR-0156 T-8).
func TestHelpLLMPersonaTablesUseStructuredMetadata(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	personaStart := strings.Index(output, "## Persona System")
	if personaStart == -1 {
		t.Fatal("could not locate ## Persona System section in bar help llm output")
	}
	personaSection := output[personaStart:]

	// Persona axis tables must use Heuristics column (from structured metadata)
	if !strings.Contains(personaSection, "Heuristics") {
		t.Error("ADR-0156 T-8: Persona System section must have Heuristics column in token tables")
	}
	// Persona axis tables must use Distinctions column (from structured metadata)
	if !strings.Contains(personaSection, "Distinctions") {
		t.Error("ADR-0156 T-8: Persona System section must have Distinctions column in token tables")
	}
}

// TestLLMHelpChannelAffinityAndTokenClarity verifies ADR-0106 decisions are
// reflected in bar help llm output:
//
//	D1: code/html/shellscript mention sim/probe task-affinity restriction
//	D3: § Token Catalog mentions compound directionals
//	D4: taxonomy description is channel-adaptive ("Output adapts to channel")
//	     (visual moved to method axis; no longer channel-adaptive by design)
//	D5: fix task description contains disambiguation note
//	D6: order method description contains sort disambiguation note
func TestLLMHelpChannelAffinityAndTokenClarity(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	incompStart := strings.Index(output, "### Incompatibilities")
	if incompStart == -1 {
		t.Fatal("could not locate ### Incompatibilities section")
	}
	sectionStart := incompStart + len("### Incompatibilities")
	sectionEnd := strings.Index(output[sectionStart:], "\n##")
	var incomp string
	if sectionEnd == -1 {
		incomp = output[sectionStart:]
	} else {
		incomp = output[sectionStart : sectionStart+sectionEnd]
	}

	// D1: sim/probe task-affinity for code-output channels
	if !strings.Contains(incomp, "sim") || !strings.Contains(incomp, "prose") {
		t.Error("D1: § Incompatibilities missing sim/probe task-affinity rule for code-output channels (expected 'sim' and 'prose')")
	}

	// D3: compound directionals documented somewhere in the output
	if !strings.Contains(output, "compound") || !strings.Contains(output, "fly rog") {
		t.Error("D3: bar help llm output missing compound directional documentation (expected 'compound' and 'fly rog')")
	}

	// D4: taxonomy description is channel-adaptive; visual is now a method token and no longer channel-adaptive
	catalogStart := strings.Index(output, "## Token Catalog")
	if catalogStart == -1 {
		t.Fatal("could not locate ## Token Catalog section")
	}
	catalog := output[catalogStart:]
	// The channel adaptation is stated as a CONSTRUCT PARTITION rather than the former
	// "Output adapts to channel: code channel → ...; no channel → ..." member list, which left
	// 29 of 32 channels matching no branch and falling through to the no-channel case. The
	// property is that taxonomy's description says how the hierarchy adapts to the active
	// channel. The old assertion matched the literal phrase anywhere in the catalog, so any of
	// the three enumerating forms satisfied it; this one is anchored to taxonomy's own row.
	var taxRow string
	for _, line := range strings.Split(catalog, "\n") {
		if strings.HasPrefix(line, "| `taxonomy` |") {
			taxRow = line
			break
		}
	}
	if taxRow == "" {
		t.Fatal("D4: could not locate taxonomy row in Token Catalog")
	}
	// Anchor on the taxonomy-SPECIFIC mapping, not the general frame. The general
	// "where the channel has a construct / where it has none" partition lives in the form AXIS
	// description (AXIS_KEY_TO_AXIS_DESC["form"]) and is delivered to every form, so asserting it
	// here would pass on text that says nothing about taxonomy. What only taxonomy can state is
	// which construct carries a hierarchy — a type system of interfaces and enums.
	if !strings.Contains(taxRow, "type system of interfaces") {
		t.Errorf("D4: taxonomy description missing its channel-specific mapping; got:\n%s", taxRow)
	}

	// D5 and D6 are token description changes validated by the grammar itself;
	// the grammar load and TestLLMHelpHeuristicsTokensExist cover regressions.
	// Spot-check that fix and order descriptions contain new guidance by checking
	// the catalog section contains the key phrases.
	if !strings.Contains(catalog, "reformat") {
		t.Error("D5: Token Catalog missing 'reformat' disambiguation in fix task description")
	}
	if !strings.Contains(catalog, "sort") || !strings.Contains(strings.ToLower(catalog), "order") {
		t.Error("D6: Token Catalog missing sort/order disambiguation text")
	}
}

// TestLLMHelpADR0107TokenDescriptions verifies that ADR-0107 token description
// updates are reflected in the Token Catalog section of bar help llm output.
// Note: D1c (interactive-form constraint) is superseded by ADR-0108 which
// rewrites these forms as channel-adaptive; D2–D5 remain in force.
//
//	D2:  adr channel description notes task-affinity
//	D3:  facilitate form description notes sim+facilitate combination
//	D4:  scaffold form description notes audience guidance
//	D5:  problem form description notes context-affinity
func TestLLMHelpADR0107TokenDescriptions(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	catalogStart := strings.Index(output, "## Token Catalog")
	if catalogStart == -1 {
		t.Fatal("could not locate ## Token Catalog section")
	}
	catalog := output[catalogStart:]

	// D2: adr channel task-affinity in description
	if !strings.Contains(catalog, "decision-making tasks") {
		t.Error("D2: Token Catalog missing 'decision-making tasks' note in adr channel description")
	}

	// D3: sim+facilitate guidance
	if !strings.Contains(catalog, "facilitation") {
		t.Error("D3: Token Catalog missing facilitation guidance in facilitate description")
	}

	// D4: scaffold audience guidance
	if !strings.Contains(catalog, "learning-oriented") {
		t.Error("D4: Token Catalog missing 'learning-oriented' audience note in scaffold description")
	}

	// D5: problem form context-affinity. Like D2, this content moved out of the Token
	// Catalog description into CROSS_AXIS_COMPOSITION, so it renders in Choosing Form
	// rather than in the catalog prose. The property is that the affinity is reachable
	// in LLM help, not that it lives in the description.
	if !strings.Contains(output, "reformat task in bar's grammar") {
		t.Error("D5: problem form task-affinity missing from LLM help (expected via Choosing Form)")
	}
}

// TestLLMHelpADR0107Decisions verifies that ADR-0107 D2 (adr channel
// task-affinity) is reflected in bar help llm § Choosing Channel.
// After ADR-0148 Part C, cross-axis content moved from Token Guidance (guidance prose)
// to Choosing Channel (rendered from CROSS_AXIS_COMPOSITION).
// Note: D1 (interactive-form conflicts) is superseded by ADR-0108.
func TestLLMHelpADR0107Decisions(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	// D2: adr channel task-affinity restriction appears in Choosing Channel section
	choosingChannelStart := strings.Index(output, "### Choosing Channel")
	if choosingChannelStart == -1 {
		t.Fatal("D2: could not locate ### Choosing Channel section")
	}
	sectionEnd := strings.Index(output[choosingChannelStart:], "\n##")
	var choosingChannel string
	if sectionEnd == -1 {
		choosingChannel = output[choosingChannelStart:]
	} else {
		choosingChannel = output[choosingChannelStart : choosingChannelStart+sectionEnd]
	}
	if !strings.Contains(choosingChannel, "`adr`") {
		t.Error("D2: § Choosing Channel missing adr channel task-affinity data (ADR-0148 Part C moved it here from Token Guidance)")
	}
}

// TestLLMHelpADR0108Decisions verifies that ADR-0108 decisions are reflected:
//
//	D1: quiz/cocreate/facilitate Token Catalog entries contain channel-adaptive language
//	D2: § Incompatibilities does NOT contain an interactive-form conflict rule for these tokens
func TestLLMHelpADR0108Decisions(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	catalogStart := strings.Index(output, "## Token Catalog")
	if catalogStart == -1 {
		t.Fatal("could not locate ## Token Catalog section")
	}
	catalog := output[catalogStart:]

	// D1: channel-adaptive language in form descriptions
	if !strings.Contains(catalog, "format-shaping channel") {
		t.Error("D1: Token Catalog missing channel-adaptive language (expected 'format-shaping channel') in quiz/cocreate/facilitate")
	}

	// D2: interactive-form conflict section is gone from § Incompatibilities
	incompStart := strings.Index(output, "### Incompatibilities")
	if incompStart == -1 {
		t.Fatal("could not locate ### Incompatibilities section")
	}
	sectionStart := incompStart + len("### Incompatibilities")
	sectionEnd := strings.Index(output[sectionStart:], "\n##")
	var incomp string
	if sectionEnd == -1 {
		incomp = output[sectionStart:]
	} else {
		incomp = output[sectionStart : sectionStart+sectionEnd]
	}
	if strings.Contains(incomp, "Interactive-form conflicts") {
		t.Error("D2: § Incompatibilities still contains 'Interactive-form conflicts' section — should be removed by ADR-0108")
	}
}

func TestEmbeddedSkillsUseTaskTerminology(t *testing.T) {
	err := fs.WalkDir(embeddedSkills, "skills", func(path string, d fs.DirEntry, err error) error {
		if err != nil || d.IsDir() || !strings.HasSuffix(path, ".md") {
			return err
		}
		data, readErr := fs.ReadFile(embeddedSkills, path)
		if readErr != nil {
			t.Fatalf("failed to read %s: %v", path, readErr)
		}
		content := string(data)
		for i, line := range strings.Split(content, "\n") {
			if strings.Contains(strings.ToLower(line), "static prompt") {
				t.Errorf("%s:%d contains 'static prompt': %s", path, i+1, strings.TrimSpace(line))
			}
		}
		return nil
	})
	if err != nil {
		t.Fatalf("failed to walk embedded skills: %v", err)
	}
}

// TestAxisTokenCatalogHasHeuristicsAndDistinctions specifies ADR-0155 T-10:
// the axis token catalog tables use Heuristics + Distinctions columns (not
// the legacy Notes + When to use columns). Spot-checks gist completeness token
// (has distinctions) and wardley form token (heuristics present).
func TestAxisTokenCatalogHasHeuristicsAndDistinctions(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "tokens", false)
	output := buf.String()

	if !strings.Contains(output, "| Heuristics |") {
		t.Error("axis token catalog tables must have Heuristics column (ADR-0155 T-10)")
	}
	if !strings.Contains(output, "| Distinctions |") {
		t.Error("axis token catalog tables must have Distinctions column (ADR-0155 T-10)")
	}
	// gist completeness token: has distinctions -> 'vs skim' must appear
	if !strings.Contains(output, "vs skim") {
		t.Error("completeness/gist must reference skim in Distinctions column (ADR-0155 T-10)")
	}
	// wardley form token: has heuristic 'genesis to commodity'
	if !strings.Contains(output, "genesis to commodity") {
		t.Error("form/wardley must have 'genesis to commodity' heuristic (ADR-0155 T-10)")
	}
}

// TestHelpLLMDocumentsCompareMode specifies that bar help llm includes compare mode
// documentation so LLM agents can discover and use the comma-separated axis syntax.
// ADR-0161 Stage 1.
func TestHelpLLMDocumentsCompareMode(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	if !strings.Contains(output, "Compare Mode") {
		t.Error("bar help llm must include a Compare Mode section")
	}
	if !strings.Contains(output, "method=diagnose,mapping") {
		t.Error("bar help llm compare mode must show a comma-separated example")
	}
	if !strings.Contains(output, "one axis") {
		t.Error("bar help llm compare mode must state the one-axis constraint")
	}
}

// TestHelpLLMCompactMentionsCompareMode specifies that the compact form also surfaces
// compare mode so agents using --compact still discover it.
func TestHelpLLMCompactMentionsCompareMode(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "", true)
	output := buf.String()

	if !strings.Contains(output, "Compare") {
		t.Error("bar help llm --compact must mention compare mode")
	}
}

// TestHelpLLMBarOutputIsGoverningInstruction verifies that bar help llm
// explicitly states that the bar output is the governing instruction —
// not a source of information to parse while planning independently.
func TestHelpLLMBarOutputIsGoverningInstruction(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelpAllSections(&buf, grammar)
	output := buf.String()

	if !strings.Contains(output, "governing instruction") {
		t.Error("bar help llm must state that bar output is the governing instruction, not information to parse")
	}
	if !strings.Contains(output, "prior plan") {
		t.Error("bar help llm must warn against proceeding from a prior plan after reading bar output")
	}
}

// TestHelpLLMPreBarToolCallConstraint verifies that the Usage Guidance for
// Automated/Agent Contexts section documents the pre-bar tool call constraint:
// bar CLI commands are permitted before bar build runs, but domain exploration
// (file reads, searches) must not precede the first bar build execution.
func TestHelpLLMPreBarToolCallConstraint(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "architecture", false)
	output := buf.String()

	usageStart := strings.Index(output, "### Usage Guidance for Automated/Agent Contexts")
	if usageStart == -1 {
		t.Fatal("could not locate ### Usage Guidance for Automated/Agent Contexts section")
	}
	sectionEnd := strings.Index(output[usageStart:], "\n###")
	var usageSection string
	if sectionEnd == -1 {
		usageSection = output[usageStart:]
	} else {
		usageSection = output[usageStart : usageStart+sectionEnd]
	}

	if !strings.Contains(usageSection, "domain exploration") {
		t.Error("Usage Guidance must prohibit domain exploration before bar build")
	}
	if !strings.Contains(usageSection, "bar") && !strings.Contains(usageSection, "CLI") {
		t.Error("Usage Guidance must explicitly permit bar CLI commands before bar build")
	}
}

// TestHelpLLMAutomationFlags verifies that bar help llm documents --no-input and
// --command so LLMs and automation scripts can discover non-interactive usage.
func TestHelpLLMAutomationFlags(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "automation", false)
	output := buf.String()

	if !strings.Contains(output, "--no-input") {
		t.Error("bar help llm must document --no-input for automation scripts")
	}
	if !strings.Contains(output, "--command") {
		t.Error("bar help llm must document --command for bar tui2 seeding")
	}
}

// TestTopologyAxisInLLMHelp verifies ADR-0236: topology axis appears in bar help llm
// output with all required sections (grammar BNF, ordered axes, partner axes,
// Choosing Topology heuristic section).
func TestTopologyAxisInLLMHelp(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "heuristics", false)
	output := buf.String()

	if !strings.Contains(output, "topology") {
		t.Error("topology axis missing from bar help llm output (orderedAxes not updated)")
	}
	if !strings.Contains(output, "Choosing Topology") {
		t.Error("Choosing Topology heuristic section missing from bar help llm output")
	}
}

// TestTopologyAxisInGrammarBNF verifies that the Grammar BNF section includes
// a <topology-value> line (ADR-0236 §Go/CLI item 5).
func TestTopologyAxisInGrammarBNF(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "architecture", false)
	output := buf.String()

	if !strings.Contains(output, "topology") {
		t.Error("<topology-value> line missing from Grammar BNF section in bar help llm")
	}
}

// TestTopologyAxisInPartnerAxes verifies that topology is registered in the partnerAxes
// slice in renderCrossAxisComposition (ADR-0236 §Go/CLI item 5). Topology tokens will
// appear in rendered cross-axis output once CROSS_AXIS_COMPOSITION entries reference them;
// this test verifies the infrastructure is in place.
func TestTopologyAxisInPartnerAxes(t *testing.T) {
	// Verify topology is a recognised axis in the grammar (loaded from JSON).
	grammar := loadCompletionGrammar(t)
	if _, ok := grammar.Axes.Definitions["topology"]; !ok {
		t.Error("topology axis missing from grammar.Axes.Definitions — grammar JSON not updated")
	}
	if _, ok := grammar.Axes.RoutingConcept["topology"]; !ok {
		t.Error("topology axis missing from grammar.Axes.RoutingConcept — AXIS_KEY_TO_ROUTING_CONCEPT not exported")
	}
}

// TestTopologyTokenInUsagePatterns specifies that at least one usage pattern in the
// grammar includes a topology token, so the LLM can see how topology combines with
// other axes. ADR-0236.
func TestTopologyTokenInUsagePatterns(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	topologyTokens := map[string]bool{"solo": true, "witness": true, "audit": true, "relay": true, "blind": true}
	for _, pattern := range grammar.Patterns {
		for _, tokens := range pattern.Tokens {
			for _, token := range tokens {
				if topologyTokens[token] {
					return // found one — test passes
				}
			}
		}
	}
	t.Error("no usage pattern includes a topology token (solo/witness/audit/relay/blind) — add one to USAGE_PATTERNS in axisConfig.py")
}

// TestChoosingTopologyHasTriggerHeuristics specifies that the "Choosing Topology"
// section in bar help llm contains trigger-phrase heuristics beyond routing-concept
// bullets. ADR-0236: topology axis discoverability requires when-to-reach-for-topology
// guidance, not just concept→token mappings.
func TestChoosingTopologyHasTriggerHeuristics(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderTokenSelectionHeuristics(&buf, grammar, false)
	output := buf.String()

	start := strings.Index(output, "### Choosing Topology")
	if start == -1 {
		t.Fatal("bar help llm output missing ### Choosing Topology section")
	}
	end := strings.Index(output[start:], "### Choosing Completeness")
	if end == -1 {
		end = len(output) - start
	}
	section := output[start : start+end]

	// Trigger heuristics must appear — phrases that describe when to reach for
	// topology, not just routing-concept → token mappings.
	triggers := []string{
		"handoff",
		"adversarial",
		"reconstruct",
		"assumption",
		"unobserved",
	}
	for _, phrase := range triggers {
		if !strings.Contains(section, phrase) {
			t.Errorf("### Choosing Topology section missing trigger heuristic phrase %q — section only has routing-concept bullets, not when-to-reach-for guidance", phrase)
		}
	}
}

// TestBlindCodeCompositionRuleRendered specifies that the blind+code resolution —
// assumption blocks carried as structured comments inside code-only output — is reachable.
// ADR-0085 C22-R1.
//
// This originally asserted the rule appeared in `### Choosing Topology`, which renders from
// CROSS_AXIS_COMPOSITION. The test's own name said "composition" while the entry was filed as a
// cautionary, and the entry text opened with the words "blind+code composition" — a layer
// mismatch. Cycle 35 moved it to COMPOSITIONS, which strengthens the property rather than
// weakening it: cautionary entries render only on the token-SELECTION paths, whereas a
// composition is injected into the build prompt's COMPOSITION RULES section and so reaches the
// model when blind and code are actually co-present. Asserted against the shipped composition.
func TestBlindCodeCompositionRuleRendered(t *testing.T) {
	grammar := loadCompletionGrammar(t)

	var rule string
	for _, c := range grammar.Compositions {
		if c.Name == "blind+code" {
			rule = c.Prose
			break
		}
	}
	if rule == "" {
		t.Fatal("blind+code composition missing from grammar COMPOSITIONS")
	}
	if !strings.Contains(rule, "comment") {
		t.Errorf("blind+code composition must describe comment-based assumption reconstruction (expected 'comment'); got:\n%s", rule)
	}
	if !strings.Contains(rule, "assumption block") {
		t.Errorf("blind+code composition must name blind's assumption blocks; got:\n%s", rule)
	}
}

// TestTopologyCapacityGuidanceDelivered replaces C22-R2's witness+skim/gist case.
//
// R2 originally asserted the guidance appeared in `### Choosing Topology`, which renders from
// CROSS_AXIS_COMPOSITION. Cycle 36 found the two witness cautionaries asserted a conflict where a
// resolution already existed — the shipped blind+skim composition compresses assumption blocks to
// one-line headers and keeps the dependency reference — and that the same compression rule applies to
// all four externalizing topology tokens against both absolute caps. The rule moved to the topology
// axis description, which is a strictly wider delivery: an axis description reaches the model in the
// build prompt where the tokens are active, whereas a cautionary renders only on the token-selection
// paths. Asserted against the axis description so the property is checked where it now lives.
func TestTopologyCapacityGuidanceDelivered(t *testing.T) {
	grammar := loadCompletionGrammar(t)

	desc := grammar.Axes.AxisDescriptions["topology"]
	if desc == "" {
		t.Fatal("topology axis description missing")
	}
	for _, phrase := range []string{
		"caps depth absolutely",
		"compresses to its shortest labelled form",
		"only the elaboration is suppressed",
	} {
		if !strings.Contains(desc, phrase) {
			t.Errorf("topology axis description missing capacity guidance %q; got:\n%s", phrase, desc)
		}
	}
}

// TestChoosingTopologyC22Recommendations specifies that bar help llm Choosing Topology
// section contains all four ADR-0085 cycle-22 recommendations:
// R2: witness+skim/gist guidance; R3: audit+probe natural; R4: relay+notebook natural;
// R5: witness+gate natural.
func TestChoosingTopologyC22Recommendations(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "heuristics", false)
	output := buf.String()

	start := strings.Index(output, "### Choosing Topology")
	if start == -1 {
		t.Fatal("bar help llm output missing ### Choosing Topology section")
	}
	end := strings.Index(output[start:], "### Choosing Completeness")
	if end == -1 {
		end = len(output) - start
	}
	section := output[start : start+end]

	cases := []struct {
		name    string
		phrases []string
		msg     string
	}{
		{
			"R3: audit+probe natural",
			[]string{"audit", "probe"},
			"audit+probe natural pairing missing from ### Choosing Topology",
		},
		{
			"R4: relay+notebook natural",
			[]string{"relay", "notebook"},
			"relay+notebook natural pairing missing from ### Choosing Topology",
		},
		{
			"R5: witness+gate natural",
			[]string{"witness", "gate"},
			"witness+gate natural pairing missing from ### Choosing Topology",
		},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			for _, phrase := range tc.phrases {
				if !strings.Contains(section, phrase) {
					t.Errorf("%s (missing phrase %q)", tc.msg, phrase)
				}
			}
		})
	}
}

// TestHelpLLMNavigationEndpoint tests Option B: bar help llm becomes a small navigation guide
// D1: output under 10KB; D2: lists --section; D3: lists bar help token; D6: constraint updated
func TestHelpLLMNavigationEndpoint(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "", false)
	output := buf.String()

	// D1: navigation endpoint must be small
	const maxBytes = 10 * 1024
	if len(output) > maxBytes {
		t.Errorf("D1: bar help llm output is %d bytes, want <= %d; it must be a navigation endpoint, not the full reference", len(output), maxBytes)
	}

	// D2: must list --section as a sub-command
	if !strings.Contains(output, "--section") {
		t.Error("D2: bar help llm navigation endpoint must mention --section <name> as a way to load deep content")
	}

	// D3: must list bar help token as a sub-command
	if !strings.Contains(output, "bar help token") {
		t.Error("D3: bar help llm navigation endpoint must mention 'bar help token <slug>' for per-token detail")
	}

	// D6: loading constraint must permit --section and bar help token
	if strings.Contains(output, "with no arguments and not piped") {
		t.Error("D6: loading constraint still forbids arguments; must be updated to permit --section and bar help token forms")
	}
}

// TestHelpTokenSubcommand tests D4+D5: bar help token <slug> exists and returns per-token detail
func TestHelpTokenSubcommand(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer

	// D4: renderHelpToken must exist and succeed for a known token
	err := renderHelpToken(&buf, grammar, "show")
	if err != nil {
		t.Fatalf("D4: renderHelpToken(\"show\") returned error: %v", err)
	}

	output := buf.String()

	// D5: output must include definition/heuristics/distinctions content
	if !strings.Contains(output, "show") {
		t.Error("D5: bar help token output must include the token name")
	}
	if !strings.Contains(strings.ToLower(output), "heuristic") && !strings.Contains(strings.ToLower(output), "when to use") {
		t.Error("D5: bar help token output must include heuristics or when-to-use guidance")
	}
}

// TestHelpTokenAxisDistinctionsIncludeNote specifies that bar help token for an axis token
// renders distinction entries with both the token name AND the note text, not just "vs token".
func TestHelpTokenAxisDistinctionsIncludeNote(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("load grammar: %v", err)
	}
	// Find an axis token that has distinctions with a non-empty note
	var testSlug, wantNote string
	outer:
	for axis, tokens := range grammar.Axes.Definitions {
		for token := range tokens {
			meta := grammar.AxisMetadataFor(axis, token)
			if meta == nil {
				continue
			}
			for _, d := range meta.Distinctions {
				if strings.TrimSpace(d.Note) != "" {
					slug := grammar.slugForToken(token)
					if slug == "" {
						slug = token
					}
					testSlug = slug
					wantNote = d.Note
					break outer
				}
			}
		}
	}
	if testSlug == "" {
		t.Skip("no axis token with non-empty distinction note found in grammar")
	}

	var buf bytes.Buffer
	if err := renderHelpToken(&buf, grammar, testSlug); err != nil {
		t.Fatalf("renderHelpToken(%q) error: %v", testSlug, err)
	}
	output := buf.String()

	// The note text must appear in output — not just the token name
	if !strings.Contains(output, wantNote) {
		t.Errorf("renderHelpToken(%q) distinctions missing note text %q\noutput:\n%s", testSlug, wantNote, output)
	}
}

// TestHelpTokenAxisTokenShowsAxisDescription verifies that bar help token for an axis token
// includes the axis-level description so callers understand which category the token belongs to.
func TestHelpTokenAxisTokenShowsAxisDescription(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("load grammar: %v", err)
	}
	// Use "flow" (method axis) — method has a well-known axis description
	var buf bytes.Buffer
	if err := renderHelpToken(&buf, grammar, "flow"); err != nil {
		t.Fatalf("renderHelpToken(flow): %v", err)
	}
	output := buf.String()
	axisDesc := grammar.AxisLevelDescription("method")
	if axisDesc == "" {
		t.Skip("method axis has no axis description in grammar — run make bar-grammar-update")
	}
	if !strings.Contains(output, axisDesc) {
		t.Errorf("renderHelpToken(flow) should include axis description %q\noutput:\n%s", axisDesc, output)
	}
}

// TestHelpTokenPersona verifies that bar help token works for persona tokens (audience, voice, tone, intent).
func TestHelpTokenPersona(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("load grammar: %v", err)
	}
	cases := []struct {
		slug string
		axis string
	}{
		{"to-programmer", "audience"},
		{"to-managers", "audience"},
	}
	for _, tc := range cases {
		t.Run(tc.slug, func(t *testing.T) {
			var buf bytes.Buffer
			if err := renderHelpToken(&buf, grammar, tc.slug); err != nil {
				t.Fatalf("renderHelpToken(%q) returned error: %v", tc.slug, err)
			}
			output := buf.String()
			if !strings.Contains(output, tc.slug) && !strings.Contains(output, tc.axis) {
				t.Errorf("renderHelpToken(%q) output missing slug or axis\noutput:\n%s", tc.slug, output)
			}
			if !strings.Contains(strings.ToLower(output), "description") && !strings.Contains(output, "**") {
				t.Errorf("renderHelpToken(%q) output missing description content\noutput:\n%s", tc.slug, output)
			}
		})
	}
}

// TestLLMHelpSequencesDispatchPointer verifies that the sequences section points
// agents to `bar help dispatch` for the live protocol instead of inlining prose steps.
func TestLLMHelpSequencesDispatchPointer(t *testing.T) {
	grammar := loadCompletionGrammar(t)
	var buf bytes.Buffer
	renderLLMHelp(&buf, grammar, "sequences", false)
	output := buf.String()
	if !strings.Contains(output, "bar help dispatch") {
		t.Errorf("sequences section should reference 'bar help dispatch' as the live protocol source\noutput:\n%s", output)
	}
}

// TestHelpTokenPersonaAxisAndKanji asserts that persona-family tokens (voice,
// audience, tone, intent) render the same header block as the seven axis-family
// tokens. The persona branch of renderTokenHelp omitted both the **Axis** line
// and the **Kanji** line even though AxisLevelDescription and PersonaKanji are
// populated for these axes, so a reader of `bar help token as-pm` could not see
// which axis the token belongs to or its kanji.
func TestHelpTokenPersonaAxisAndKanji(t *testing.T) {
	cases := []struct {
		slug string
		axis string
		desc string
	}{
		{"as-pm", "voice", "Who is speaking"},
		{"to-team", "audience", "Who this is for"},
		{"kindly", "tone", "emotional register"},
	}
	for _, tc := range cases {
		t.Run(tc.slug, func(t *testing.T) {
			var stdout, stderr bytes.Buffer
			if exit := Run([]string{"help", "token", tc.slug}, os.Stdin, &stdout, &stderr); exit != 0 {
				t.Fatalf("help token %s exited %d: %s", tc.slug, exit, stderr.String())
			}
			out := stdout.String()

			axisLine := "**Axis**: " + tc.axis + " — "
			if !strings.Contains(out, axisLine) {
				t.Errorf("missing %q in help token %s output:\n%s", axisLine, tc.slug, out)
			}
			if !strings.Contains(out, tc.desc) {
				t.Errorf("axis description %q absent for %s; axis line should carry it", tc.desc, tc.slug)
			}
			if !strings.Contains(out, "**Kanji**: ") {
				t.Errorf("missing **Kanji** line in help token %s output:\n%s", tc.slug, out)
			}
		})
	}
}

// TestHelpTokenFieldOrderMatchesAcrossFamilies pins the header order so the two
// render paths cannot drift apart again.
func TestHelpTokenFieldOrderMatchesAcrossFamilies(t *testing.T) {
	order := []string{"**Axis**: ", "**Kanji**: ", "**Label**: ", "**Description**: "}
	for _, slug := range []string{"witness", "as-pm"} {
		var stdout, stderr bytes.Buffer
		if exit := Run([]string{"help", "token", slug}, os.Stdin, &stdout, &stderr); exit != 0 {
			t.Fatalf("help token %s exited %d: %s", slug, exit, stderr.String())
		}
		out := stdout.String()
		prev := -1
		for _, field := range order {
			idx := strings.Index(out, field)
			if idx < 0 {
				t.Errorf("%s: missing field %q", slug, field)
				continue
			}
			if idx < prev {
				t.Errorf("%s: field %q out of order", slug, field)
			}
			prev = idx
		}
	}
}
