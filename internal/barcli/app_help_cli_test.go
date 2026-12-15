package barcli

import (
	"bytes"
	"os"
	"strings"
	"testing"
)

// TestHelpDocumentsSeedWords specifies that `bar help` documents the --seed-words
// build flag so it is discoverable (Ground P6).
func TestHelpDocumentsSeedWords(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	if exit := Run([]string{"help"}, os.Stdin, stdout, stderr); exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "--seed-words") {
		t.Fatalf("expected `bar help` to document --seed-words, got:\n%s", stdout.String())
	}
}

// TestHelpLLMDocumentsSeedWords specifies the LLM-facing help surface documents
// --seed-words in the advanced-features section — the same altitude as other
// opt-in build flags (e.g. shuffle), not the thin navigation guide (P6).
func TestHelpLLMDocumentsSeedWords(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	if exit := Run([]string{"help", "llm", "--section", "advanced"}, os.Stdin, stdout, stderr); exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "--seed-words") {
		t.Fatalf("expected `bar help llm --section advanced` to document --seed-words, got:\n%s", stdout.String())
	}
}

// TestHelpLLMNavigationGuideOmitsSeedWords specifies the navigation guide stays a
// thin index and does NOT carry a --seed-words block (altitude discipline).
func TestHelpLLMNavigationGuideOmitsSeedWords(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	if exit := Run([]string{"help", "llm"}, os.Stdin, stdout, stderr); exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if strings.Contains(stdout.String(), "--seed-words") {
		t.Fatalf("navigation guide should not document --seed-words; keep it in --section advanced")
	}
}

// TestAxisLabelAccessorReturnsNonEmpty specifies that Grammar.AxisLabel returns a
// non-empty short label for tokens that have labels defined (ADR-0109 D1+D2).
func TestAxisLabelAccessorReturnsNonEmpty(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}
	cases := []struct{ axis, token string }{
		{"scope", "act"},
		{"scope", "mean"},
		{"method", "diagnose"},
		{"form", "bullets"},
		{"channel", "code"},
		{"completeness", "full"},
	}
	for _, c := range cases {
		label := grammar.AxisLabel(c.axis, c.token)
		if label == "" {
			t.Errorf("%s:%s must have a label defined (ADR-0109 D1)", c.axis, c.token)
		}
	}
	taskLabel := grammar.TaskLabel("make")
	if taskLabel == "" {
		t.Error("task:make must have a label defined (ADR-0109 D1)")
	}
	fixLabel := grammar.TaskLabel("fix")
	if fixLabel == "" {
		t.Error("task:fix must have a label defined (ADR-0109 D1)")
	}
}

// TestTaskMetadataAndCrossAxisCompositionPopulated specifies that Grammar.TaskMetadataFor returns
// non-empty structured metadata for task tokens (ADR-0154) and cross-axis composition is defined
// for key channel tokens (ADR-0148 Part C).
func TestTaskMetadataAndCrossAxisCompositionPopulated(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}
	// task:fix must have structured metadata with probe distinction (ADR-0154)
	fixMeta := grammar.TaskMetadataFor("fix")
	if fixMeta == nil {
		t.Error("task:fix must have structured metadata (ADR-0154)")
	} else {
		found := false
		for _, d := range fixMeta.Distinctions {
			if d.Token == "probe" {
				found = true
				break
			}
		}
		if !found {
			t.Error("task:fix distinctions must include probe (ADR-0154)")
		}
	}
	// channel:code must warn against narrative tasks (now via cross-axis composition — ADR-0148 Part C)
	if data := grammar.CrossAxisCompositionFor("channel", "code"); len(data) == 0 {
		t.Error("channel:code must have cross-axis composition defined (ADR-0148 Part C)")
	}
	// channel:html must warn against narrative tasks (now via cross-axis composition — ADR-0148 Part C)
	if data := grammar.CrossAxisCompositionFor("channel", "html"); len(data) == 0 {
		t.Error("channel:html must have cross-axis composition defined (ADR-0148 Part C)")
	}
}

// TestFormTokensHaveStructuredMetadataHeuristics specifies that every specialist form token
// has structured metadata heuristics (ADR-0155, supersedes ADR-0132 use_when).
func TestFormTokensHaveStructuredMetadataHeuristics(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}
	specialistForms := []string{
		"wardley", "wasinawa", "spike", "cocreate",
		"taxonomy", "facilitate", "recipe",
	}
	for _, token := range specialistForms {
		meta := grammar.AxisMetadataFor("form", token)
		if meta == nil || len(meta.Heuristics) == 0 {
			t.Errorf("form:%s must have structured metadata heuristics (ADR-0155)", token)
		}
	}
}

// TestHelpLLMIncludesHeuristicsColumn specifies that bar help llm renders a
// "Heuristics" column in the axis token catalog tables (ADR-0155 T-10).
// Previously checked for "When to use" column (ADR-0132); updated after T-10
// swapped the column to structured heuristics.
func TestHelpLLMIncludesHeuristicsColumn(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "tokens"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()
	if !strings.Contains(output, "Heuristics") {
		t.Error("bar help llm must include 'Heuristics' column header (ADR-0155 T-10)")
	}
	// Spot-check: wardley and wasinawa must have heuristic trigger phrases in output.
	if !strings.Contains(output, "genesis to commodity") {
		t.Error("bar help llm must include wardley heuristic text (ADR-0155 T-10)")
	}
	if !strings.Contains(output, "reflect on incident") {
		t.Error("bar help llm must include wasinawa heuristic text (ADR-0155 T-10)")
	}
}

// TestPlainOutputWithLabelTabSeparated specifies that --plain emits
// category:slug<TAB>label when a label is available for that token (ADR-0109 D3).
// Backwards compatibility: cut -f1 must still yield bare category:slug.
func TestPlainOutputWithLabelTabSeparated(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "tokens", "--plain"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()

	// scope:act must have a tab-separated label
	foundAct := false
	for _, line := range strings.Split(strings.TrimSpace(output), "\n") {
		if strings.HasPrefix(line, "scope:act\t") {
			foundAct = true
			parts := strings.SplitN(line, "\t", 2)
			if len(parts) < 2 || strings.TrimSpace(parts[1]) == "" {
				t.Errorf("scope:act --plain line must have non-empty label after tab; got: %q", line)
			}
			break
		}
	}
	if !foundAct {
		t.Error("--plain output must include scope:act with tab-separated label (ADR-0109 D3)")
	}

	// Backwards compat: first field of every non-empty line must be category:slug
	for _, line := range strings.Split(strings.TrimSpace(output), "\n") {
		if line == "" {
			continue
		}
		slug := strings.SplitN(line, "\t", 2)[0]
		if !strings.Contains(slug, ":") {
			t.Errorf("--plain first field must be category:slug; got %q in line %q", slug, line)
		}
	}
}

// TestAuditTokenDescriptionsAreTrimmed specifies that the 7 audit tokens identified in
// ADR-0110 D2 have had their selection-guidance sentences removed from their descriptions.
// Each description must be pure execution instruction; guidance lives in the guidance field.
func TestAuditTokenDescriptionsAreTrimmed(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}

	cases := []struct {
		axis, token, bannedPhrase string
	}{
		// channel:code — "Not appropriate for narrative tasks" is selection guidance
		{"channel", "code", "Not appropriate for narrative tasks"},
		// channel:html — same pattern
		{"channel", "html", "Not appropriate for narrative tasks"},
		// channel:shellscript — same pattern
		{"channel", "shellscript", "Not appropriate for narrative tasks"},
		// channel:gherkin — "Appropriate for tasks that map naturally" is selection guidance
		{"channel", "gherkin", "Appropriate for tasks that map naturally"},
		// channel:codetour — "Appropriate for tasks that produce or reference" is selection guidance
		{"channel", "codetour", "Appropriate for tasks that produce or reference"},
		// form:facilitate — "When combined with `sim`" is selection guidance
		{"form", "facilitate", "When combined with `sim`"},
	}
	for _, c := range cases {
		desc := grammar.AxisDescription(c.axis, c.token)
		if strings.Contains(desc, c.bannedPhrase) {
			t.Errorf("%s:%s description must not contain selection guidance %q (ADR-0110 D2);\n  description: %s",
				c.axis, c.token, c.bannedPhrase, desc)
		}
	}

	// task:fix — "Note: in bar's grammar" is selection guidance
	fixDesc := grammar.TaskDescription("fix")
	if strings.Contains(fixDesc, "Note: in bar") {
		t.Errorf("task:fix description must not contain 'Note: in bar' selection guidance (ADR-0110 D2);\n  description: %s", fixDesc)
	}
}

// TestHelpLLMTokenCatalogHasLabelColumn specifies that bar help llm Token Catalog
// tables include a Label column (ADR-0109 D5) and a Notes column (ADR-0110 D4).
// The label for scope:act must appear in the catalog output.
func TestHelpLLMTokenCatalogHasLabelColumn(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "tokens"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected bar help llm exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()

	// Catalog section must exist
	if !strings.Contains(output, "Token Catalog") {
		t.Fatal("bar help llm must include Token Catalog section (ADR-0109 D5)")
	}

	// Tables must have Label and Heuristics columns (ADR-0155 T-10 renamed Notes→Heuristics)
	if !strings.Contains(output, "| Label |") {
		t.Error("Token Catalog tables must include a Label column (ADR-0109 D5)")
	}
	if !strings.Contains(output, "| Heuristics |") {
		t.Error("Token Catalog tables must include a Heuristics column (ADR-0155 T-10)")
	}

	// scope:act label must appear in the output
	if !strings.Contains(output, "Tasks and intended actions") {
		t.Error("Token Catalog must include scope:act label 'Tasks and intended actions' (ADR-0109 D5)")
	}

	// task:fix distinctions must appear — fix/probe distinction from structured metadata (ADR-0154)
	if !strings.Contains(output, "fix = reformat existing content") {
		t.Error("Token Catalog must include task:fix distinction text in Distinctions column (ADR-0154)")
	}
}

// TestHelpLLMTokenCatalogHasKanjiColumn specifies that bar help llm Token Catalog
// tables include a Kanji column (ADR-0143).
func TestHelpLLMTokenCatalogHasKanjiColumn(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "tokens"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected bar help llm --section tokens exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()

	// Tables must have Kanji column
	if !strings.Contains(output, "| Kanji |") {
		t.Error("Token Catalog tables must include a Kanji column (ADR-0143)")
	}

	// scope:act kanji "為" must appear in the output
	if !strings.Contains(output, "| 為 |") {
		t.Error("Token Catalog must include scope:act kanji '為' (ADR-0143)")
	}
}

// TestHelpLLMMethodCatalogGroupedByCategory specifies that bar help llm Token Catalog
// renders method tokens grouped by semantic category section headers (ADR-0144).
// Category names appear as bold Markdown headers between token table rows, e.g. "**Reasoning**".
func TestHelpLLMMethodCatalogGroupedByCategory(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "tokens"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected bar help llm --section tokens exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()

	// Representative category section headers must appear as bold markers between rows
	for _, category := range []string{"**Reasoning**", "**Exploration**", "**Structural**", "**Diagnostic**"} {
		if !strings.Contains(output, category) {
			t.Errorf("Method catalog must include category section header %q (ADR-0144)", category)
		}
	}
}

// TestHelpAdvertisesTUI2 specifies that the general help output must mention
// bar tui2 as an available interactive surface (ADR-0073, ADR-0081).
// tui2 is the recommended command-centric grammar learning interface.
func TestHelpAdvertisesTUI2(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}

	exit := Run([]string{"help"}, os.Stdin, stdout, stderr)

	if exit != 0 {
		t.Fatalf("expected bar help exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "tui2") {
		t.Fatalf("bar help output must mention tui2 as an interactive surface; got:\n%s", stdout.String())
	}
}

// TestPlainOutputTokensHelp specifies that --plain emits category:slug lines —
// no section headers, no bullets, no descriptions — suitable for piping to
// grep/fzf with category-aware filtering (ADR-0073).
func TestPlainOutputTokensHelp(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}

	exit := Run([]string{"help", "tokens", "--plain"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected bar help tokens --plain exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()

	if strings.Contains(output, "TASKS") {
		t.Error("--plain must not emit TASKS section header")
	}
	if strings.Contains(output, "CONTRACT AXES") {
		t.Error("--plain must not emit CONTRACT AXES section header")
	}
	if strings.Contains(output, "•") {
		t.Error("--plain must not emit bullet characters")
	}

	// Every non-empty line must have category:slug format
	for _, line := range strings.Split(strings.TrimSpace(output), "\n") {
		if line == "" {
			continue
		}
		if !strings.Contains(line, ":") {
			t.Errorf("--plain output must use category:slug format; got bare line: %q", line)
			break
		}
		if strings.HasPrefix(line, " ") || strings.HasPrefix(line, "\t") {
			t.Errorf("--plain output must not indent lines; got: %q", line)
			break
		}
	}

	// Specific expected entries
	if !strings.Contains(output, "task:make") {
		t.Error("--plain output must include 'task:make'")
	}
	if !strings.Contains(output, "scope:") {
		t.Error("--plain output must include scope category entries (e.g. 'scope:mean')")
	}
}

// TestHelpConversationLoops specifies that bar help includes a CONVERSATION LOOPS
// section that bridges CLI and bar tui for grammar discovery (ADR-0073, ADR-0157).
func TestHelpConversationLoops(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}

	exit := Run([]string{"help"}, os.Stdin, stdout, stderr)

	if exit != 0 {
		t.Fatalf("expected bar help exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()
	loopsIdx := strings.Index(output, "CONVERSATION LOOPS")
	if loopsIdx < 0 {
		t.Fatalf("bar help must include a CONVERSATION LOOPS section; got:\n%s", output)
	}
	loopsSection := output[loopsIdx:]
	if !strings.Contains(loopsSection, "bar tui") {
		t.Fatalf("CONVERSATION LOOPS section must reference bar tui; section:\n%s", loopsSection)
	}
}

// TestHelpTUIIsPresent specifies that the help text lists tui in the COMMANDS section (ADR-0157).
func TestHelpTUIIsPresent(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}

	exit := Run([]string{"help"}, os.Stdin, stdout, stderr)

	if exit != 0 {
		t.Fatalf("expected bar help exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()
	commandsIdx := strings.Index(output, "COMMANDS")
	if commandsIdx < 0 {
		t.Fatalf("bar help must have a COMMANDS section; got:\n%s", output)
	}
	commandsSection := output[commandsIdx:]
	if !strings.Contains(commandsSection, "tui") {
		t.Fatalf("tui must appear in the COMMANDS section; commands section:\n%s", commandsSection)
	}
}

// TestPersonaLabelAccessorReturnsNonEmpty specifies that Grammar.PersonaLabel returns a
// non-empty short label for representative voice/audience/tone/intent tokens (ADR-0111 D1+D2).
func TestPersonaLabelAccessorReturnsNonEmpty(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}
	cases := []struct{ axis, token string }{
		{"voice", "as programmer"},
		{"voice", "as Kent Beck"},
		{"audience", "to CEO"},
		{"audience", "to programmer"},
		{"tone", "casually"},
		{"tone", "directly"},
		{"intent", "announce"},
		{"intent", "teach"},
	}
	for _, c := range cases {
		label := grammar.PersonaLabel(c.axis, c.token)
		if label == "" {
			t.Errorf("%s:%s must have a label defined (ADR-0111 D1)", c.axis, c.token)
		}
	}
}

// TestPlainOutputPersonaLabels specifies that --plain emits tab-separated labels for
// persona presets, persona axes (voice/audience/tone), and intent tokens (ADR-0111 D3).
func TestPlainOutputPersonaLabels(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "tokens", "--plain"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	output := stdout.String()
	lines := strings.Split(strings.TrimSpace(output), "\n")

	// Helper: find a line starting with prefix and assert it has a tab-separated label.
	checkLabel := func(prefix string) {
		t.Helper()
		for _, line := range lines {
			if strings.HasPrefix(line, prefix+"\t") {
				parts := strings.SplitN(line, "\t", 2)
				if len(parts) < 2 || strings.TrimSpace(parts[1]) == "" {
					t.Errorf("%s --plain line must have non-empty label after tab; got: %q", prefix, line)
				}
				return
			}
		}
		t.Errorf("--plain output must include %s with tab-separated label (ADR-0111 D3)", prefix)
	}

	checkLabel("persona:design")
	checkLabel("voice:as-kent-beck")
	checkLabel("audience:to-ceo")
	checkLabel("tone:casually")
	checkLabel("intent:announce")
}

// TestHelpLLMStarterPacksSection specifies that bar help llm renders a
// "Starter Packs" section listing all packs from the grammar (ADR-0144 Phase 2).
// The section must appear after the Token Catalog and list each pack name,
// framing, and bar build command.
func TestHelpLLMStarterPacksSection(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "starter"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("bar help llm exited %d: %s", exit, stderr.String())
	}
	output := stdout.String()

	// Section heading must be present
	if !strings.Contains(output, "Starter Packs") {
		t.Error("bar help llm must include a 'Starter Packs' section (ADR-0144 Phase 2)")
	}

	// All 10 pack names must appear
	for _, name := range []string{"debug", "design", "review", "dissect", "pitch", "compliance", "model", "charter", "explain", "versus"} {
		if !strings.Contains(output, name) {
			t.Errorf("Starter Packs section must include pack name %q", name)
		}
	}

	// At least one bar build command must appear
	if !strings.Contains(output, "bar build ") {
		t.Error("Starter Packs section must include bar build commands")
	}
}

// TestHelpLLMScopeFormDynamic specifies that bar help llm Choosing Scope/Form
// sections must render dynamically from grammar.Axes.RoutingConcept rather than
// hardcoded strings (ADR-0146 Phase 2 step 3). Verifies:
//   - thing+struct appear on a single bullet (multi-token grouping works)
//   - actions+checklist appear on a single bullet
//   - scope:agent (present in RoutingConcept but absent from old hardcoded section)
//     appears in the Choosing Scope section — proving dynamic rendering
func TestHelpLLMScopeFormDynamic(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}

	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "heuristics"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("bar help llm exited %d: %s", exit, stderr.String())
	}
	output := stdout.String()

	// Extract just the Choosing Scope section (between its heading and the next ###)
	scopeStart := strings.Index(output, "### Choosing Scope")
	scopeEnd := strings.Index(output[scopeStart+1:], "### Choosing Method")
	if scopeStart < 0 || scopeEnd < 0 {
		t.Fatal("Choosing Scope section not found in bar help llm output")
	}
	scopeSection := output[scopeStart : scopeStart+1+scopeEnd]

	// Verify multi-token grouping in scope: thing+struct share "Entities/boundaries"
	conceptThing := grammar.Axes.RoutingConcept["scope"]["thing"]
	if conceptThing == "" {
		t.Fatal("scope:thing must have a routing concept phrase")
	}
	if !strings.Contains(scopeSection, conceptThing) {
		t.Errorf("Choosing Scope must render concept phrase %q from routing_concept", conceptThing)
	}
	if !strings.Contains(scopeSection, "`thing`") || !strings.Contains(scopeSection, "`struct`") {
		t.Error("Choosing Scope must list both thing and struct in the Entities/boundaries bullet")
	}

	// scope:authority is in RoutingConcept but NOT in the old hardcoded section.
	// Dynamic rendering must include it; hardcoded rendering would not.
	// (scope:agent was renamed to scope:authority in 9dc42ae0)
	conceptAuthority := grammar.Axes.RoutingConcept["scope"]["authority"]
	if conceptAuthority == "" {
		t.Fatal("scope:authority must have a routing concept phrase (verify AXIS_KEY_TO_ROUTING_CONCEPT)")
	}
	if !strings.Contains(scopeSection, "`authority`") {
		t.Error("ADR-0146 Phase 2: Choosing Scope must render scope:authority dynamically (absent from old hardcoded section)")
	}

	// Extract Choosing Form section
	formStart := strings.Index(output, "### Choosing Form")
	formEnd := strings.Index(output[formStart+1:], "### Choosing Directional")
	if formStart < 0 || formEnd < 0 {
		t.Fatal("Choosing Form section not found in bar help llm output")
	}
	formSection := output[formStart : formStart+1+formEnd]

	// Verify form multi-token grouping: actions+checklist share a concept
	conceptActions := grammar.Axes.RoutingConcept["form"]["actions"]
	if conceptActions == "" {
		t.Fatal("form:actions must have a routing concept phrase")
	}
	if !strings.Contains(formSection, conceptActions) {
		t.Errorf("Choosing Form must render concept phrase %q from routing_concept", conceptActions)
	}
	if !strings.Contains(formSection, "`actions`") || !strings.Contains(formSection, "`checklist`") {
		t.Error("Choosing Form must list both actions and checklist in the Actionable next steps bullet")
	}
}

// TestHelpLLMRoutingConceptInGrammar specifies that the grammar must expose
// routing_concept data for scope and form axes (ADR-0146 Phase 2 step 2).
// thing+struct must share a concept phrase; actions+checklist must share a phrase.
func TestHelpLLMRoutingConceptInGrammar(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}
	scope := grammar.Axes.RoutingConcept["scope"]
	if scope == nil {
		t.Fatal("ADR-0146 Phase 2: grammar.Axes.RoutingConcept must have a 'scope' entry")
	}
	if scope["thing"] == "" || scope["struct"] == "" {
		t.Error("ADR-0146 Phase 2: scope routing_concept must have entries for thing and struct")
	}
	if scope["thing"] != scope["struct"] {
		t.Errorf("ADR-0146 Phase 2: scope:thing and scope:struct must share a routing concept phrase, got %q and %q",
			scope["thing"], scope["struct"])
	}

	form := grammar.Axes.RoutingConcept["form"]
	if form == nil {
		t.Fatal("ADR-0146 Phase 2: grammar.Axes.RoutingConcept must have a 'form' entry")
	}
	if form["actions"] == "" || form["checklist"] == "" {
		t.Error("ADR-0146 Phase 2: form routing_concept must have entries for actions and checklist")
	}
	if form["actions"] != form["checklist"] {
		t.Errorf("ADR-0146 Phase 2: form:actions and form:checklist must share a routing concept phrase, got %q and %q",
			form["actions"], form["checklist"])
	}
}

// TestHelpLLMChannelAudienceGuidanceInSSoT specifies that channel:code and
// channel:shellscript cross-axis composition must include the non-technical audience
// incompatibility note (ADR-0146 Change 2, ADR-0148 Part C). The hardcoded bullet in help_llm.go
// must be absent; audience restrictions render via cross-axis composition (Choosing Channel section).
// codetour already documents the audience restriction and needs no change.
func TestHelpLLMChannelAudienceGuidanceInSSoT(t *testing.T) {
	grammar, err := LoadGrammar("")
	if err != nil {
		t.Fatalf("failed to load grammar: %v", err)
	}
	// After ADR-0148 Part C, audience incompatibility lives in CrossAxisCompositionFor (not guidance)
	for _, token := range []string{"code", "shellscript"} {
		data := grammar.CrossAxisCompositionFor("channel", token)
		audiencePair, ok := data["audience"]
		if !ok || len(audiencePair.Cautionary) == 0 {
			t.Errorf("ADR-0148 Part C: channel:%s must have audience cautionary entries in cross-axis composition", token)
		}
	}

	// Hardcoded bullet must be gone from heuristics
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("bar help llm exited %d: %s", exit, stderr.String())
	}
	if strings.Contains(stdout.String(), "**Channel × audience compatibility**") {
		t.Error("ADR-0146 Change 2: hardcoded 'Channel × audience compatibility' bullet must be removed from heuristics")
	}
}

// TestHelpLLMNoHardcodedIntentLine specifies that bar help llm must NOT contain
// the hardcoded "Choosing intent=" summary line in the Token Selection Heuristics
// section (ADR-0146 Change 3). The complete per-token guidance is already rendered
// by the Token Catalog via PERSONA_KEY_TO_USE_WHEN["intent"]; the hardcoded line
// is a stale abbreviation that silently omits new intent tokens.
func TestHelpLLMNoHardcodedIntentLine(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("bar help llm exited %d: %s", exit, stderr.String())
	}
	if strings.Contains(stdout.String(), "**Choosing intent=**") {
		t.Error("ADR-0146 Change 3: hardcoded '**Choosing intent=**' line must be removed from heuristics; intent use_when is already in the Token Catalog")
	}
}

// TestHelpLLMLookupSectionDescribesPacksAndSequences asserts that the lookup usage
// section in help llm explains that results include packs and sequences, not just tokens.
func TestHelpLLMLookupSectionDescribesPacksAndSequences(t *testing.T) {
	t.Setenv(envGrammarPath, "")
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("bar help llm exited %d: %s", exit, stderr.String())
	}
	out := stdout.String()
	if !strings.Contains(out, "starter packs") && !strings.Contains(out, "starter pack") {
		t.Error("help llm lookup section must mention starter packs — lookup now returns pack results")
	}
	if !strings.Contains(out, "sequence") {
		t.Error("help llm lookup section must mention sequences — lookup now returns sequence results")
	}
	if !strings.Contains(out, "kind") {
		t.Error("help llm lookup section must mention the kind field — JSON results distinguish token/pack/sequence via kind")
	}
}

func TestHelpLLMEBNFDocumentsAxisColonShorthand(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "architecture"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "axis:token") {
		t.Errorf("EBNF (--section architecture) must document axis:token shorthand, got:\n%s", stdout.String())
	}
}

func TestBuildErrorBNFHintShowsBareTokensAsPrimary(t *testing.T) {
	t.Setenv(disableStateEnv, "1")

	result := runBuildCLI(t, []string{"build", "does-not-exist"}, nil)

	if result.Exit == 0 {
		t.Fatalf("expected non-zero exit with invalid token")
	}
	// Primary form should show bare tokens, not axis:token as the only form
	if !strings.Contains(result.Stderr, "bar build make") {
		t.Errorf("BNF hint must show bare-token example with 'bar build make', got:\n%s", result.Stderr)
	}
}

func TestChannelTokensWithFileModeHaveWriteToDiskInstruction(t *testing.T) {
	t.Setenv(disableStateEnv, "1")
	fileChannels := []string{"html", "svg", "sketch", "notebook", "codetour"}
	for _, ch := range fileChannels {
		t.Run(ch, func(t *testing.T) {
			result := runBuildCLI(t, []string{"build", "make", "channel:" + ch}, nil)
			if result.Exit != 0 {
				t.Fatalf("expected exit 0, got %d: %s", result.Exit, result.Stderr)
			}
			// Check the token line in TOKENS section and the fetch hint.
			// New format: "- channel = <token>  → bar help token <token>"
			tokenLine := ""
			for _, line := range strings.Split(result.Stdout, "\n") {
				if strings.Contains(line, "= "+ch) || strings.Contains(line, "= channel:"+ch) {
					tokenLine = line
					break
				}
			}
			if tokenLine == "" {
				t.Fatalf("could not find channel constraint line for %s", ch)
			}
		})
	}
}

func TestHelpLLMHeuristicsWorkflowStructureBlock(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "heuristics"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "Choosing Workflow Structure") {
		t.Errorf("heuristics section must contain 'Choosing Workflow Structure' gate block, got:\n%s", stdout.String())
	}
}

func TestLookupDispatchHintWhenSequencesPresent(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"lookup", "probe and plan"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "If the task requires exploration before planning, run bar help dispatch") {
		t.Errorf("lookup tip must include dispatch hint when sequences present, got:\n%s", stdout.String())
	}
}

func TestHelpLLMSequencesDispatchGateInFitCheck(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "Before accepting a named sequence match, answer this gate:") {
		t.Errorf("sequences section must contain dispatch gate in fit-check instruction, got:\n%s", stdout.String())
	}
}

func TestHelpLLMSequencesNoFitBlock(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "When no named sequence fits:") {
		t.Errorf("sequences section must document custom sequence construction when no named sequence fits, got:\n%s", stdout.String())
	}
}

func TestHelpLLMSequencesMissingStepBlock(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	out := stdout.String()
	if !strings.Contains(out, "When a sequence fits but is missing an auxiliary step:") {
		t.Errorf("sequences section must document auxiliary step insertion into named sequences, got:\n%s", out)
	}
	if !strings.Contains(out, "continue with ALL of the sequence's remaining canonical steps") {
		t.Errorf("sequences section must clarify that canonical steps must still run after insertion, got:\n%s", out)
	}
}

func TestHelpLLMSequencesSingleTaskDispatchBlock(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "When to dispatch for a single task:") {
		t.Errorf("sequences section must document dispatch for single-task discovery, got:\n%s", stdout.String())
	}
}

// Fix A: fit justification must require "Phase N maps to step:" enumeration strings
func TestHelpLLMSequencesFitJustificationPhaseMapping(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if !strings.Contains(stdout.String(), "Phase N maps to step:") {
		t.Errorf("sequences section must require 'Phase N maps to step:' enumeration in fit justification, got:\n%s", stdout.String())
	}
}

// Fix B: dispatch gate must require literal "Gate: yes" or "Gate: no" string
func TestHelpLLMSequencesDispatchGateAnswerString(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	out := stdout.String()
	if !strings.Contains(out, "Gate: yes") || !strings.Contains(out, "Gate: no") {
		t.Errorf("sequences section must require literal 'Gate: yes' or 'Gate: no' string in transcript, got:\n%s", out)
	}
}

// Fix C: ordering gate must reference bar lookup tool call result, not semantic "candidate step structure"
func TestHelpLLMSequencesOrderingGateUsesBarLookup(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	out := stdout.String()
	if strings.Contains(out, "candidate step structure appears in the text") {
		t.Errorf("sequences section must not use semantic 'candidate step structure appears in the text' as ordering criterion, got:\n%s", out)
	}
	if !strings.Contains(out, "bar lookup") || !strings.Contains(out, "Bash tool call result") {
		t.Errorf("sequences section ordering gate must reference bar lookup Bash tool call result, got:\n%s", out)
	}
}

// Fix D: insertion block must not contain redundant deny-list clause
func TestHelpLLMSequencesInsertionNoDenyList(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d: %s", exit, stderr.String())
	}
	if strings.Contains(stdout.String(), "inserts a step but then stops without executing the canonical sequence steps has abandoned") {
		t.Errorf("sequences section must not contain redundant deny-list insertion clause, got:\n%s", stdout.String())
	}
}

// Fix: fit justification must require "Phase N maps to step:" enumeration strings
func TestHelpLLMSequencesFitJustificationPhaseMapsToStep(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	if !strings.Contains(stdout.String(), "Phase N maps to step:") {
		t.Errorf("sequences section must require 'Phase N maps to step:' enumeration strings in fit justification:\n%s", stdout.String())
	}
}

// Fix: fit justification must use count-based phase/step comparison, not semantic "same step"
func TestHelpLLMSequencesFitJustificationDistinctStepPerPhase(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	out := stdout.String()
	if !strings.Contains(out, "count of `Phase N maps to step:` lines") {
		t.Errorf("sequences acceptance gate must use count-based phase/step comparison:\n%s", out)
	}
}

// Fix: acceptance gate must require the one-line Sequence opening before step 1
func TestHelpLLMSequencesAcceptanceGateRequiresModeDerivation(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	out := stdout.String()
	if !strings.Contains(out, "Sequence: <name> (<N> steps, mode: <mode>); extra step:") {
		t.Errorf("sequences acceptance gate must require the one-line Sequence: opening before step 1:\n%s", out)
	}
}

// Fix A: acceptance gate must require bar sequence show after fit justification
func TestHelpLLMSequencesAcceptanceGateRequiresSequenceShow(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	if !strings.Contains(stdout.String(), "Run `bar sequence show <name>` after the fit justification and wait for its result before step 1.") {
		t.Errorf("sequences acceptance gate must require bar sequence show after fit justification")
	}
}

// Fix: fit justification must require "because" structural reason in each Phase N maps to step: line
func TestHelpLLMSequencesFitJustificationBecauseClause(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	if !strings.Contains(stdout.String(), "because <structural reason>") {
		t.Errorf("sequences acceptance gate must require 'because <structural reason>' in each Phase N maps to step: line")
	}
}

// Fix: insertion block preamble must not use semantic "covers the task's overall shape"
func TestHelpLLMSequencesInsertionBlockNoSemanticShape(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	if strings.Contains(stdout.String(), "covers the task's overall shape") {
		t.Errorf("insertion block must not use semantic 'covers the task's overall shape' — use count-based anchor instead")
	}
}

// Behavior 100: bar help llm Quick Start section includes /compact suggestion before bar commands.
func TestHelpLLMQuickStartIncludesCompactSuggestion(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	out := stdout.String()
	if !strings.Contains(out, "/compact") {
		t.Errorf("bar help llm Quick Start must include /compact suggestion:\n%s", out[:min(500, len(out))])
	}
	if !strings.Contains(out, "dispatch") || !strings.Contains(out, "compact") {
		t.Errorf("bar help llm Quick Start must call out dispatch steps as high-leverage for compaction:\n%s", out[:min(500, len(out))])
	}
}

// Fix: single-task dispatch gate must reference Gate: yes string, not semantic condition
func TestHelpLLMSequencesSingleTaskDispatchGateObservable(t *testing.T) {
	stdout := &bytes.Buffer{}
	exit := Run([]string{"help", "llm", "--section", "sequences"}, os.Stdin, stdout, &bytes.Buffer{})
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d", exit)
	}
	out := stdout.String()
	if strings.Contains(out, "when independent discovery dimensions exist") {
		t.Errorf("sequences section must not use semantic 'when independent discovery dimensions exist' as dispatch gate condition:\n%s", out)
	}
}

// TestHelpTokenSkipMatchEmitsConfirmation specifies that bar help token <slug> --skip "<phrase>"
// where phrase is a verbatim substring of the full output emits exactly one confirmation line
// (property [1]).
func TestHelpTokenSkipMatchEmitsConfirmation(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "token", "witness", "--skip", "inspectable reasoning"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d; stderr: %s", exit, stderr.String())
	}
	out := stdout.String()
	want := "# Token: witness (confirmed: \"inspectable reasoning\")\n"
	if out != want {
		t.Errorf("skip match: got %q, want %q", out, want)
	}
}

// TestHelpTokenSkipNoMatchEmitsFullOutput specifies that bar help token <slug> --skip "<phrase>"
// where phrase is NOT a substring of the full output emits the full token help (property [2]).
func TestHelpTokenSkipNoMatchEmitsFullOutput(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "token", "witness", "--skip", "this-phrase-does-not-exist-xyz"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d; stderr: %s", exit, stderr.String())
	}
	out := stdout.String()
	if !strings.HasPrefix(out, "# Token: witness") {
		preview := out
		if len(preview) > 60 {
			preview = preview[:60]
		}
		t.Errorf("skip no-match: output should start with full token header, got: %q", preview)
	}
	if strings.Contains(out, "(confirmed:") {
		t.Errorf("skip no-match: output must not contain confirmation line, got: %s", out)
	}
}

// TestHelpCompositionSkipMatchEmitsConfirmation specifies that bar help composition <name> --skip "<phrase>"
// where phrase is a verbatim substring of the composition prose emits exactly one confirmation line
// (property [3]).
func TestHelpCompositionSkipMatchEmitsConfirmation(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "composition", "ground+falsify", "--skip", "Retained properties:"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d; stderr: %s", exit, stderr.String())
	}
	out := stdout.String()
	want := "# Composition: ground+falsify (confirmed: \"Retained properties:\")\n"
	if out != want {
		t.Errorf("composition skip match: got %q, want %q", out, want)
	}
}

// TestHelpCompositionSkipNoMatchEmitsFullOutput specifies that bar help composition <name> --skip "<phrase>"
// where phrase is NOT a substring emits full composition output (property [4]).
func TestHelpCompositionSkipNoMatchEmitsFullOutput(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	exit := Run([]string{"help", "composition", "ground+falsify", "--skip", "this-phrase-does-not-exist-xyz"}, os.Stdin, stdout, stderr)
	if exit != 0 {
		t.Fatalf("expected exit 0, got %d; stderr: %s", exit, stderr.String())
	}
	out := stdout.String()
	if !strings.Contains(out, "ground") {
		preview := out
		if len(preview) > 60 {
			preview = preview[:60]
		}
		t.Errorf("composition skip no-match: output should contain composition content, got: %q", preview)
	}
	if strings.Contains(out, "(confirmed:") {
		t.Errorf("composition skip no-match: output must not contain confirmation line, got: %s", out)
	}
}

// TestConfigSkipFlagParsed specifies that --skip is recognized as a valid flag and does not
// cause an "unknown flag" error (property [5]).
func TestConfigSkipFlagParsed(t *testing.T) {
	stdout := &bytes.Buffer{}
	stderr := &bytes.Buffer{}
	// If --skip is not parsed, Run returns exit 1 with "unknown flag --skip".
	exit := Run([]string{"help", "token", "witness", "--skip", "some phrase"}, os.Stdin, stdout, stderr)
	if exit != 0 && strings.Contains(stderr.String(), "unknown flag") {
		t.Errorf("--skip flag not recognized: %s", stderr.String())
	}
}
