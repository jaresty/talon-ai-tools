package barcli

import (
	"fmt"
	"io"
	"sort"
	"strings"
	"time"
)

// renderHelpToken prints definition, heuristics, distinctions, and routing_concept for a single token slug.
func renderHelpToken(w io.Writer, grammar *Grammar, slug string) error {
	canonical := grammar.slugToCanonical[strings.ToLower(slug)]
	if canonical == "" {
		return fmt.Errorf("unknown token %q", slug)
	}

	// Try task tokens first
	if meta := grammar.TaskMetadataFor(canonical); meta != nil {
		fmt.Fprintf(w, "# Token: %s (task)\n\n", slug)
		label := grammar.TaskLabel(canonical)
		if label != "" {
			fmt.Fprintf(w, "**Label**: %s\n\n", label)
		}
		fmt.Fprintf(w, "**Definition**: %s\n\n", meta.Definition)
		if len(meta.Heuristics) > 0 {
			fmt.Fprintf(w, "**Heuristics** (when to use):\n")
			for _, h := range meta.Heuristics {
				fmt.Fprintf(w, "- %s\n", h)
			}
			fmt.Fprintf(w, "\n")
		}
		if len(meta.Distinctions) > 0 {
			fmt.Fprintf(w, "**Distinctions** (vs. similar tokens):\n")
			for _, d := range meta.Distinctions {
				fmt.Fprintf(w, "- **%s**: %s\n", d.Token, d.Note)
			}
			fmt.Fprintf(w, "\n")
		}
		if rc := grammar.TaskRoutingConcept(canonical); rc != "" {
			fmt.Fprintf(w, "**Routing concept**: %s\n\n", rc)
		}
		return nil
	}

	// Try axis tokens
	orderedAxes := []string{"completeness", "scope", "method", "form", "channel", "directional", "topology"}
	for _, axis := range orderedAxes {
		tokens, exists := grammar.Axes.Definitions[axis]
		if !exists {
			continue
		}
		desc, found := tokens[canonical]
		if !found {
			continue
		}
		fmt.Fprintf(w, "# Token: %s (%s)\n\n", slug, axis)
		if axisDesc := grammar.AxisLevelDescription(axis); axisDesc != "" {
			fmt.Fprintf(w, "**Axis**: %s — %s\n\n", axis, axisDesc)
		}
		kanji := grammar.AxisKanji(axis, canonical)
		if kanji != "" {
			fmt.Fprintf(w, "**Kanji**: %s\n\n", kanji)
		}
		label := grammar.AxisLabel(axis, canonical)
		if label != "" {
			fmt.Fprintf(w, "**Label**: %s\n\n", label)
		}
		fmt.Fprintf(w, "**Description**: %s\n\n", strings.TrimSpace(desc))
		if meta := grammar.AxisMetadataFor(axis, canonical); meta != nil && len(meta.Heuristics) > 0 {
			fmt.Fprintf(w, "**Heuristics** (when to use): %s\n\n", strings.Join(meta.Heuristics, "; "))
		}
		if meta := grammar.AxisMetadataFor(axis, canonical); meta != nil && len(meta.Distinctions) > 0 {
			fmt.Fprintf(w, "**Distinctions** (vs. similar tokens):\n")
			for _, d := range meta.Distinctions {
				fmt.Fprintf(w, "- **%s**: %s\n", d.Token, d.Note)
			}
			fmt.Fprintf(w, "\n")
		}
		if rc := grammar.AxisRoutingConcept(axis, canonical); rc != "" {
			fmt.Fprintf(w, "**Routing concept**: %s\n\n", rc)
		}
		return nil
	}

	// Try persona tokens (voice, audience, tone, intent)
	for _, personaAxis := range []string{"voice", "audience", "tone", "intent"} {
		set := grammar.PersonaTokenSet(personaAxis)
		if _, ok := set[canonical]; !ok {
			continue
		}
		fmt.Fprintf(w, "# Token: %s (%s)\n\n", slug, personaAxis)
		if axisDesc := grammar.AxisLevelDescription(personaAxis); axisDesc != "" {
			fmt.Fprintf(w, "**Axis**: %s — %s\n\n", personaAxis, axisDesc)
		}
		if kanji := grammar.PersonaKanji(personaAxis, canonical); kanji != "" {
			fmt.Fprintf(w, "**Kanji**: %s\n\n", kanji)
		}
		label := grammar.PersonaLabel(personaAxis, canonical)
		if label != "" {
			fmt.Fprintf(w, "**Label**: %s\n\n", label)
		}
		desc := grammar.PersonaDescription(personaAxis, canonical)
		if desc != "" {
			fmt.Fprintf(w, "**Description**: %s\n\n", strings.TrimSpace(desc))
		}
		if meta := grammar.PersonaMetadataFor(personaAxis, canonical); meta != nil {
			if len(meta.Heuristics) > 0 {
				fmt.Fprintf(w, "**Heuristics** (when to use): %s\n\n", strings.Join(meta.Heuristics, "; "))
			}
			if len(meta.Distinctions) > 0 {
				fmt.Fprintf(w, "**Distinctions** (vs. similar tokens):\n")
				for _, d := range meta.Distinctions {
					fmt.Fprintf(w, "- **%s**: %s\n", d.Token, d.Note)
				}
				fmt.Fprintf(w, "\n")
			}
		}
		if rc := grammar.PersonaRoutingConcept(personaAxis, canonical); rc != "" {
			fmt.Fprintf(w, "**Routing concept**: %s\n\n", rc)
		}
		return nil
	}

	return fmt.Errorf("token %q not found in any axis or persona", slug)
}

// renderNavigationGuide emits a small (<10KB) navigation index for bar help llm with no section argument.
// It lists available --section names and the bar help token subcommand so agents load only what they need.
func renderNavigationGuide(w io.Writer, grammar *Grammar) {
	fmt.Fprintf(w, "# Bar CLI Reference — Navigation Guide\n\n")
	fmt.Fprintf(w, "Generated: %s | Grammar Schema Version: %s\n\n", time.Now().UTC().Format(time.RFC3339), grammar.SchemaVersion)
	fmt.Fprintf(w, "**Loading constraint**: `bar help llm` is a navigation endpoint. Load deep content on demand:\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar help llm --section quickstart    # quick-start examples and grammar overview\n")
	fmt.Fprintf(w, "bar help llm --section architecture  # token ordering, axis capacities, EBNF grammar\n")
	fmt.Fprintf(w, "bar help llm --section cheatsheet    # one-line token summary table\n")
	fmt.Fprintf(w, "bar help llm --section tokens        # full token catalog with definitions\n")
	fmt.Fprintf(w, "bar help llm --section persona       # persona system (voice, audience, tone, intent)\n")
	fmt.Fprintf(w, "bar help llm --section rules         # composition rules and incompatibilities\n")
	fmt.Fprintf(w, "bar help llm --section patterns      # usage patterns by task type\n")
	fmt.Fprintf(w, "bar help llm --section heuristics    # token selection heuristics (Choosing Method etc.)\n")
	fmt.Fprintf(w, "bar help llm --section advanced      # advanced features (compare mode, topology)\n")
	fmt.Fprintf(w, "bar help llm --section sequences     # named multi-step sequences\n")
	fmt.Fprintf(w, "bar help llm --section metadata      # schema version and generation metadata\n")
	fmt.Fprintf(w, "\n")
	fmt.Fprintf(w, "# Per-token deep detail (definition, heuristics, distinctions, routing_concept):\n")
	fmt.Fprintf(w, "bar help token <slug>                # e.g. bar help token show\n")
	fmt.Fprintf(w, "\n")
	fmt.Fprintf(w, "# Intent-to-token discovery — returns tokens, starter packs (kind=pack), sequences (kind=sequence), and build flags (kind=flag):\n")
	fmt.Fprintf(w, "bar lookup \"<intent>\"               # e.g. bar lookup \"compare options\"\n")
	fmt.Fprintf(w, "bar lookup \"<intent>\" --axis method  # restrict to one axis (tokens only; kind=flag not shown under an axis filter)\n")
	fmt.Fprintf(w, "bar lookup debug                     # pack:debug shows → bar build command inline; sequence:debug-cycle shows step count\n")
	fmt.Fprintf(w, "bar lookup \"<intent>\"                # a kind=flag result shows a runnable bar build flag command inline (see --section advanced)\n")
	fmt.Fprintf(w, "bar lookup \"<intent>\" --json         # each result has kind, token, command fields\n")
	fmt.Fprintf(w, "\n")
	fmt.Fprintf(w, "# Token disambiguation guide (ADR-0237):\n")
	fmt.Fprintf(w, "bar guide <token>                    # e.g. bar guide probe — near-neighbor disambiguation and combination guidance\n")
	fmt.Fprintf(w, "```\n\n")
	fmt.Fprintf(w, "## Recommended loading pattern for agents\n\n")
	fmt.Fprintf(w, "1. **Discover tokens, packs, and sequences by intent**: `bar lookup \"<intent>\"` — no reference load needed\n")
	fmt.Fprintf(w, "2. **Get token detail**: `bar help token <slug>` — loads one token's full metadata\n")
	fmt.Fprintf(w, "3. **Disambiguate between near-neighbor tokens**: `bar guide <token>` — side-by-side distinctions and combination guidance\n")
	fmt.Fprintf(w, "4. **Check composition rules**: `bar help llm --section rules` — loads composition rules only\n")
	fmt.Fprintf(w, "5. **Plan a workflow**: `bar help llm --section heuristics` — loads choosing-X guidance\n")
	fmt.Fprintf(w, "6. **Full reference**: `bar help llm --section tokens` — loads complete token catalog\n\n")
	fmt.Fprintf(w, "Use `bar help llm --section <name>` or `bar help token <slug>` rather than loading the full reference.\n")
	fmt.Fprintf(w, "\n## Context window\n\n")
	fmt.Fprintf(w, "If the conversation is long or context feels dense, run `/compact` before invoking bar commands. Dispatch steps are especially high-leverage — each spawned agent inherits the full context overhead, so compacting before a dispatch step multiplies the savings.\n")
}

// renderLLMHelp generates a comprehensive Markdown reference document optimized for LLM consumption.
// If section is empty, renders the navigation guide. If section is non-empty, renders only that section.
// If compact is true, outputs tables only without descriptions or examples.
func renderLLMHelp(w io.Writer, grammar *Grammar, section string, compact bool) {
	// When no section is requested, emit the navigation guide instead of the full reference.
	if section == "" && !compact {
		renderNavigationGuide(w, grammar)
		return
	}

	shouldRender := func(sectionName string) bool {
		return section == "" || section == sectionName
	}

	// Render section header when filtering to a specific section
	if section != "" && !compact {
		fmt.Fprintf(w, "# Bar CLI Reference — Section: %s\n\n", section)
		fmt.Fprintf(w, "Generated: %s | Grammar Schema Version: %s\n\n---\n\n", time.Now().UTC().Format(time.RFC3339), grammar.SchemaVersion)
	}

	if shouldRender("quickstart") {
		renderQuickStart(w, compact)
	}
	if shouldRender("architecture") {
		renderGrammarArchitecture(w, grammar, compact)
	}
	if shouldRender("cheatsheet") {
		renderTokenCheatSheet(w, grammar, compact)
	}
	if shouldRender("tokens") {
		renderTokenCatalog(w, grammar, compact)
	}
	if shouldRender("persona") {
		renderPersonaSystem(w, grammar, compact)
	}
	if shouldRender("rules") {
		renderCompositionRules(w, grammar, compact)
	}
	if shouldRender("patterns") {
		renderUsagePatterns(w, grammar, compact)
	}
	if shouldRender("starter") {
		renderStarterPacks(w, grammar, compact)
	}
	if shouldRender("heuristics") {
		renderTokenSelectionHeuristics(w, grammar, compact)
	}
	if shouldRender("advanced") {
		renderAdvancedFeatures(w, compact)
	}
	if shouldRender("automation") {
		renderAutomationFlags(w, compact)
	}
	if shouldRender("sequences") {
		renderLLMSequencesSection(w, grammar, compact)
	}
	if shouldRender("metadata") {
		renderMetadata(w, grammar, compact)
	}
}

func renderQuickStart(w io.Writer, compact bool) {
	if compact {
		fmt.Fprintf(w, "## Quick Start\n\n")
		fmt.Fprintf(w, "```bash\n")
		fmt.Fprintf(w, "bar build <tokens>... --subject \"your text\"\n")
		fmt.Fprintf(w, "```\n\n")
		return
	}
	fmt.Fprintf(w, "## Quick Start\n\n")
	fmt.Fprintf(w, "Bar constructs structured prompts by combining tokens from multiple axes:\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "# Basic usage\n")
	fmt.Fprintf(w, "bar build <tokens>... --subject \"your text\"\n\n")
	fmt.Fprintf(w, "# Example: Decision-making prompt\n")
	fmt.Fprintf(w, "bar build diff thing full branch variants --subject \"Choose between Redis and Postgres\"\n\n")
	fmt.Fprintf(w, "# Example: Understanding flow\n")
	fmt.Fprintf(w, "bar build show time full flow walkthrough --subject \"Explain the authentication process\"\n\n")
	fmt.Fprintf(w, "# Lateral creative seed (opt-in): inject N random concrete nouns as an oblique prompt.\n")
	fmt.Fprintf(w, "# --seed-words N adds a LATERAL SEED section (default 0 = off); --seed S makes the\n")
	fmt.Fprintf(w, "# selection reproducible (resolved seed echoed to stderr). Use for brainstorming/lateral thinking.\n")
	fmt.Fprintf(w, "bar build make --seed-words 2 --seed 42 --subject \"Redesign the onboarding flow\"\n\n")
	fmt.Fprintf(w, "# Intent-to-token lookup: find tokens, starter packs, sequences, and build flags by goal\n")
	fmt.Fprintf(w, "# Results include tokens (kind=token), starter packs (kind=pack), sequences (kind=sequence), and build flags (kind=flag).\n")
	fmt.Fprintf(w, "# Pack results include the runnable bar build command inline.\n")
	fmt.Fprintf(w, "# Sequence results include step count and bar sequence show <name> for detail.\n")
	fmt.Fprintf(w, "# Flag results (e.g. flag:seed-words on creative intent) include the runnable bar build ... flag command inline — append the flag to your build.\n")
	fmt.Fprintf(w, "bar lookup \"root cause\"             # → method:diagnose, task:probe, sequence:debug-cycle, ...\n")
	fmt.Fprintf(w, "bar lookup debug                     # → pack:debug (→ bar build command), sequence:debug-cycle, tokens\n")
	fmt.Fprintf(w, "bar lookup debug --axis method       # filter to method axis only (tokens only when axis filter set)\n")
	fmt.Fprintf(w, "bar lookup \"compare options\" --json  # machine-readable JSON; each result has kind, token, command fields\n")
	fmt.Fprintf(w, "\n# Contextual lookup (ADR-0234): use --subject/--addendum to guide token discovery\n")
	fmt.Fprintf(w, "# --subject = the source material or topic (what the prompt is about)\n")
	fmt.Fprintf(w, "# --addendum = a task directive that refines how to handle the subject (e.g. focus, constraints, output style)\n")
	fmt.Fprintf(w, "# Splitting them mirrors how bar build uses the same flags — use both when you have both.\n")
	fmt.Fprintf(w, "# Mode B — discovery (no query): subject+addendum drive BM25 ranking across all tokens\n")
	fmt.Fprintf(w, "bar lookup --subject \"JWT validation Go middleware\"                              # what it's about\n")
	fmt.Fprintf(w, "bar lookup --subject \"JWT validation Go middleware\" --addendum \"focus on error paths and edge cases\"  # with task directive\n")
	fmt.Fprintf(w, "bar lookup --subject \"JWT validation\" --addendum \"step by step with examples\" --axis task  # scoped to task axis\n")
	fmt.Fprintf(w, "# Mode A — confirmation (query + context): tiers preserved, reranked by context score\n")
	fmt.Fprintf(w, "bar lookup \"explain to audience\" --subject \"auth code\" --addendum \"for a junior engineer\" --json  # context_score shows fit\n")
	fmt.Fprintf(w, "bar lookup \"describe step by step\" --subject \"auth code\" --addendum \"focus on error paths\" --json  # all three: query+subject+addendum\n")
	fmt.Fprintf(w, "```\n\n")
}

func renderGrammarArchitecture(w io.Writer, grammar *Grammar, compact bool) {
	if compact {
		fmt.Fprintf(w, "## Grammar Architecture\n\n")
		fmt.Fprintf(w, "Order: [persona] [static] [topology] [completeness] [scope 0-2] [method 0-5] [form] [channel] [directional]\n\n")
		return
	}
	fmt.Fprintf(w, "## Grammar Architecture\n\n")
	fmt.Fprintf(w, "### Token Ordering\n\n")
	fmt.Fprintf(w, "Tokens must follow this order:\n\n")
	fmt.Fprintf(w, "```\n")
	fmt.Fprintf(w, "[persona] [static] [topology] [completeness] [scope...] [method...] [form] [channel] [directional]\n")
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "### Axis Capacity\n\n")
	fmt.Fprintf(w, "- **Tasks**: 1 token (required)\n")
	fmt.Fprintf(w, "- **Topology**: 0-1 token\n")
	fmt.Fprintf(w, "- **Completeness**: 0-1 token\n")
	fmt.Fprintf(w, "- **Scope**: 0-2 tokens\n")
	fmt.Fprintf(w, "- **Method**: 0-5 tokens\n")
	fmt.Fprintf(w, "- **Form**: 0-1 token\n")
	fmt.Fprintf(w, "- **Channel**: 0-1 token\n")
	fmt.Fprintf(w, "- **Directional**: 0-1 token\n")
	fmt.Fprintf(w, "- **Persona**: voice, audience, tone, intent axes or preset\n\n")

	fmt.Fprintf(w, "### Usage Guidance for Automated/Agent Contexts\n\n")
	fmt.Fprintf(w, "**Tasks are REQUIRED for automated usage**, despite the grammar allowing 0-1 tokens. Always select a task token to provide clear task direction. Only omit the task in manual exploratory contexts where maximum flexibility is explicitly desired. Automated responses without a task lack focus and produce open-ended, poorly structured output.\n\n")
	fmt.Fprintf(w, "**Pre-bar tool call constraint**: Before the first `bar build` tool result appears in the transcript, the only permitted tool calls are bar CLI commands (`bar help`, `bar lookup`, `bar sequence`, etc.) — make no non-bar tool call before the first `bar build` result appears. Domain exploration (file reads, searches, codebase analysis) must not precede the first bar build execution — state minimal assumptions and run bar from intent; domain exploration is the first rung of work after bar runs, not a prerequisite for running it.\n\n")
	fmt.Fprintf(w, "**Bar output is the governing instruction**: The bar output is the governing instruction for this response — do not proceed from a prior plan formed before reading the bar output. Content must derive from the bar output text, not from reasoning formed before that result appeared.\n\n")
	fmt.Fprintf(w, "**Avoid shell expansion in bar commands**: Do not use shell expansion (e.g. `$(cat file)`, `$(command)`) in bar invocations. In agent harnesses such as Claude Code, shell expansion triggers a separate permission check for each expanded command, causing unnecessary interruptions. Instead, pass content directly via `--subject \"text\"` or pipe it: `cat file | bar build ...` — these are mutually exclusive; a `bar build` invocation where `--subject` appears and `|` precedes `bar build` as a shell pipe operator in the same shell command is not valid. If file content must be referenced, read it first and pass the result as a string argument.\n\n")

	renderFormalGrammar(w, grammar, compact)

	fmt.Fprintf(w, "### Key=Value Override Syntax\n\n")
	fmt.Fprintf(w, "After the first `key=value` override, all remaining tokens must use `key=value` format:\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar build make struct method=branch form=table --subject \"text\"\n")
	fmt.Fprintf(w, "```\n\n")
}

func renderFormalGrammar(w io.Writer, grammar *Grammar, compact bool) {
	if compact {
		fmt.Fprintf(w, "### Formal Grammar (EBNF)\n\n")
		fmt.Fprintf(w, "```ebnf\n")
		fmt.Fprintf(w, "<command> ::= \"bar\" \"build\" <token-sequence> <flags>\n")
		fmt.Fprintf(w, "<token-sequence> ::= <persona-tokens>? <task-token> <constraint-tokens> <override-tokens>*\n")
		fmt.Fprintf(w, "<constraint-tokens> ::= <topology>? <completeness>? <scope>? <scope>? <method>? <method>? <method>? <method>? <method>? <form>? <channel>? <channel>? <channel>? <directional>?\n")
		fmt.Fprintf(w, "```\n\n")
		return
	}

	fmt.Fprintf(w, "### Formal Grammar Specification\n\n")
	fmt.Fprintf(w, "**For LLM agents generating bar commands: You MUST produce strings that conform to this grammar.**\n\n")

	fmt.Fprintf(w, "The grammar below uses Extended Backus-Naur Form (EBNF) notation:\n")
	fmt.Fprintf(w, "- **Angle brackets** like `<command>` denote nonterminals (placeholders to expand)\n")
	fmt.Fprintf(w, "- **Quoted strings** like `\"build\"` are literal tokens to output exactly as shown\n")
	fmt.Fprintf(w, "- **Pipe `|`** separates alternatives; choose exactly one\n")
	fmt.Fprintf(w, "- **Question mark `?`** means optional (zero or one occurrence)\n")
	fmt.Fprintf(w, "- **Asterisk `*`** means repeat zero or more times\n")
	fmt.Fprintf(w, "- **Plus `+`** means repeat one or more times\n")
	fmt.Fprintf(w, "- **Square brackets `[...]`** group optional elements\n")
	fmt.Fprintf(w, "- **Parentheses `(...)`** group required elements\n\n")

	fmt.Fprintf(w, "**Start symbol:** `<command>`\n\n")

	fmt.Fprintf(w, "```ebnf\n")
	fmt.Fprintf(w, "<command>       ::= \"bar\" \"build\" <token-sequence> <flags>\n\n")

	fmt.Fprintf(w, "<token-sequence> ::= <persona-tokens>? <task-token> <constraint-tokens> <override-tokens>*\n\n")

	fmt.Fprintf(w, "<persona-tokens> ::= (<persona-preset> | <persona-axis>)+\n\n")

	fmt.Fprintf(w, "<persona-preset> ::= \"persona=\" <preset-name>\n\n")

	fmt.Fprintf(w, "<persona-axis>   ::= <voice-token> | <audience-token> | <tone-token> | <intent-token>\n\n")

	fmt.Fprintf(w, "<voice-token>    ::= \"voice=\" <voice-value> | <voice-value>\n")
	fmt.Fprintf(w, "<audience-token> ::= \"audience=\" <audience-value> | <audience-value>\n")
	fmt.Fprintf(w, "<tone-token>     ::= \"tone=\" <tone-value> | <tone-value>\n")
	fmt.Fprintf(w, "<intent-token>   ::= \"intent=\" <intent-value> | <intent-value>\n\n")


	fmt.Fprintf(w, "<constraint-tokens> ::= <topology-token>? <completeness-token>? <scope-token>? <scope-token>? <method-token>? <method-token>? <method-token>? <method-token>? <method-token>? <form-token>? <channel-token>? <directional-token>?\n\n")

	fmt.Fprintf(w, "# Each constraint token accepts bare form or optional axis:token prefix (both are equivalent):\n")
	fmt.Fprintf(w, "# axis:token prefix scopes lookup to that axis — e.g. channel:async, method:mint\n")
	fmt.Fprintf(w, "# bare form resolves by lookup order — e.g. async, mint\n\n")
	fmt.Fprintf(w, "<topology-token>     ::= <topology-value> | \"topology:\" <topology-value>\n")
	fmt.Fprintf(w, "<completeness-token> ::= <completeness-value> | \"completeness:\" <completeness-value>\n")
	fmt.Fprintf(w, "<scope-token>        ::= <scope-value> | \"scope:\" <scope-value> | <scope-value> (\"+\" <scope-value>)+\n")
	fmt.Fprintf(w, "<method-token>       ::= <method-value> | \"method:\" <method-value> | <method-value> (\"+\" <method-value>)+\n")
	fmt.Fprintf(w, "<form-token>         ::= <form-value> | \"form:\" <form-value>\n")
	fmt.Fprintf(w, "<channel-token>      ::= <channel-value> | \"channel:\" <channel-value>\n")
	fmt.Fprintf(w, "<directional-token>  ::= <directional-value> | \"directional:\" <directional-value>\n\n")

	fmt.Fprintf(w, "<override-tokens> ::= (<axis-override> | <constraint-override> | <persona-override>)*\n\n")

	fmt.Fprintf(w, "<axis-override>       ::= \"task=\" <task-value>\n")
	fmt.Fprintf(w, "<constraint-override> ::= \"completeness=\" <completeness-value>\n")
	fmt.Fprintf(w, "                       | \"scope=\" <scope-value>\n")
	fmt.Fprintf(w, "                       | \"method=\" <method-value>\n")
	fmt.Fprintf(w, "                       | \"form=\" <form-value>\n")
	fmt.Fprintf(w, "                       | \"channel=\" <channel-value>\n")
	fmt.Fprintf(w, "                       | \"directional=\" <directional-value>\n")
	fmt.Fprintf(w, "<persona-override>    ::= \"voice=\" <voice-value>\n")
	fmt.Fprintf(w, "                       | \"audience=\" <audience-value>\n")
	fmt.Fprintf(w, "                       | \"tone=\" <tone-value>\n")
	fmt.Fprintf(w, "                       | \"intent=\" <intent-value>\n\n")

	fmt.Fprintf(w, "<flags>          ::= <subject-flag>? <addendum-flag>? <output-flag>? <format-flag>?\n\n")

	fmt.Fprintf(w, "<subject-flag>   ::= \"--subject\" <quoted-string>\n")
	fmt.Fprintf(w, "                  | \"--input\" <filepath>\n")
	fmt.Fprintf(w, "<addendum-flag>  ::= \"--addendum\" <quoted-string>\n")
	fmt.Fprintf(w, "<output-flag>    ::= \"--output\" <filepath>\n")
	fmt.Fprintf(w, "<format-flag>    ::= \"--json\"\n\n")

	fmt.Fprintf(w, "<quoted-string>  ::= '\"' <any-text> '\"'\n")
	fmt.Fprintf(w, "<filepath>       ::= <any-text-without-spaces>\n\n")

	fmt.Fprintf(w, "# Terminal values (see Token Quick Reference for complete lists)\n")

	// Static values - get from grammar
	staticTokens := make([]string, 0, len(grammar.Static.Profiles))
	for name := range grammar.Static.Profiles {
		slug := grammar.slugForToken(name)
		if slug == "" {
			slug = name
		}
		staticTokens = append(staticTokens, fmt.Sprintf("\"%s\"", slug))
	}
	sort.Strings(staticTokens)
	fmt.Fprintf(w, "<task-token>         ::= %s\n", strings.Join(staticTokens, " | "))

	// Helper function to format axis tokens
	formatAxisTokens := func(axisName string, limit int) string {
		tokens, exists := grammar.Axes.Definitions[axisName]
		if !exists {
			return "..."
		}
		slugs := make([]string, 0, len(tokens))
		for token := range tokens {
			slug := grammar.slugForToken(token)
			if slug == "" {
				slug = token
			}
			slugs = append(slugs, fmt.Sprintf("\"%s\"", slug))
		}
		sort.Strings(slugs)
		if limit > 0 && len(slugs) > limit {
			return strings.Join(slugs[:limit], " | ") + " | ..."
		}
		return strings.Join(slugs, " | ")
	}

	fmt.Fprintf(w, "<topology-value>     ::= %s\n", formatAxisTokens("topology", 5))
	fmt.Fprintf(w, "<completeness-value> ::= %s\n", formatAxisTokens("completeness", 0))
	fmt.Fprintf(w, "<scope-value>        ::= %s\n", formatAxisTokens("scope", 8))
	fmt.Fprintf(w, "<method-value>       ::= %s\n", formatAxisTokens("method", 7))
	fmt.Fprintf(w, "<form-value>         ::= %s\n", formatAxisTokens("form", 7))
	fmt.Fprintf(w, "<channel-value>      ::= %s\n", formatAxisTokens("channel", 7))
	fmt.Fprintf(w, "<directional-value>  ::= %s\n", formatAxisTokens("directional", 7))

	// Persona values - get from grammar.Persona.Axes instead of grammar.Axes.Definitions
	formatPersonaAxis := func(axisName string, limit int) string {
		tokens, exists := grammar.Persona.Axes[axisName]
		if !exists {
			return "..."
		}
		slugs := make([]string, 0, len(tokens))
		for _, token := range tokens {
			slug := grammar.slugForToken(token)
			if slug == "" {
				slug = token
			}
			slugs = append(slugs, fmt.Sprintf("\"%s\"", slug))
		}
		sort.Strings(slugs)
		if limit > 0 && len(slugs) > limit {
			return strings.Join(slugs[:limit], " | ") + " | ..."
		}
		return strings.Join(slugs, " | ")
	}

	fmt.Fprintf(w, "<voice-value>        ::= %s\n", formatPersonaAxis("voice", 7))
	fmt.Fprintf(w, "<audience-value>     ::= %s\n", formatPersonaAxis("audience", 7))
	fmt.Fprintf(w, "<tone-value>         ::= %s\n", formatPersonaAxis("tone", 0))

	// Intent values - stored separately from other persona axes
	if intentTokens, ok := grammar.Persona.Intent.AxisTokens["intent"]; ok && len(intentTokens) > 0 {
		intentSlugs := make([]string, 0, len(intentTokens))
		for _, token := range intentTokens {
			slug := grammar.slugForToken(token)
			if slug == "" {
				slug = token
			}
			intentSlugs = append(intentSlugs, fmt.Sprintf("\"%s\"", slug))
		}
		sort.Strings(intentSlugs)
		fmt.Fprintf(w, "<intent-value>       ::= %s\n", strings.Join(intentSlugs, " | "))
	}

	// Persona presets
	presetTokens := make([]string, 0, len(grammar.Persona.Presets))
	for name := range grammar.Persona.Presets {
		presetTokens = append(presetTokens, fmt.Sprintf("\"%s\"", name))
	}
	sort.Strings(presetTokens)
	if len(presetTokens) > 7 {
		fmt.Fprintf(w, "<preset-name>        ::= %s | ...\n", strings.Join(presetTokens[:7], " | "))
	} else if len(presetTokens) > 0 {
		fmt.Fprintf(w, "<preset-name>        ::= %s\n", strings.Join(presetTokens, " | "))
	} else {
		fmt.Fprintf(w, "<preset-name>        ::= ...\n")
	}
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "**Important constraints:**\n")
	fmt.Fprintf(w, "1. **Static token is REQUIRED** for LLM-generated commands\n")
	fmt.Fprintf(w, "2. **Scope**: maximum %d tokens\n", grammar.AxisSoftCap("scope"))
	fmt.Fprintf(w, "3. **Method**: maximum 5 tokens\n")
	fmt.Fprintf(w, "4. **All other constraint axes**: maximum 1 token each\n")
	fmt.Fprintf(w, "5. **Override mode**: Once you use `key=value` syntax, ALL subsequent tokens must use `key=value` format\n")
	fmt.Fprintf(w, "6. **Subject input**: A `bar build` invocation is valid only when it contains `--subject` or is preceded by `|` as a shell pipe operator, not both. Do not use `--subject` and a `|` pipe into `bar build` in the same command.\n")
	fmt.Fprintf(w, "7. **Multi-word tokens**: Use slug format with dashes (e.g., `as-teacher`, not `as teacher`)\n\n")

	fmt.Fprintf(w, "**Valid examples:**\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "# Basic structure: task + constraints + flags\n")
	fmt.Fprintf(w, "bar build make struct flow --subject \"Create login endpoint\"\n\n")

	fmt.Fprintf(w, "# With persona: persona tokens before task\n")
	fmt.Fprintf(w, "bar build voice=as-teacher show gist bullets --subject \"Explain recursion\"\n\n")

	fmt.Fprintf(w, "# With multiple constraints: follow axis capacity limits\n")
	fmt.Fprintf(w, "bar build probe struct mean flow mapping --subject \"Analyze architecture\"\n\n")

	fmt.Fprintf(w, "# With override syntax: key=value after first override\n")
	fmt.Fprintf(w, "bar build make struct method=branch form=table --subject \"Design API\"\n\n")

	fmt.Fprintf(w, "# With addendum: separate task clarification from subject\n")
	fmt.Fprintf(w, "bar build show struct --subject \"auth.go\" --addendum \"focus on security implications\"\n\n")

	fmt.Fprintf(w, "# Using stdin instead of --subject flag\n")
	fmt.Fprintf(w, "echo \"Fix the bug\" | bar build make focus steps\n")
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "**Invalid examples (and why they fail):**\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "# WRONG: Missing task token\n")
	fmt.Fprintf(w, "bar build struct flow --subject \"text\"\n")
	fmt.Fprintf(w, "# Error: task is required\n\n")

	scopeCap := grammar.AxisSoftCap("scope")
	fmt.Fprintf(w, "# WRONG: Too many scope tokens (max %d)\n", scopeCap)
	fmt.Fprintf(w, "bar build show struct mean thing time --subject \"text\"\n")
	fmt.Fprintf(w, "# Error: scope accepts maximum %d tokens\n\n", scopeCap)

	fmt.Fprintf(w, "# WRONG: Multi-word token without dashes\n")
	fmt.Fprintf(w, "bar build show voice=as teacher --subject \"text\"\n")
	fmt.Fprintf(w, "# Error: unknown token 'teacher'; did you mean 'as-teacher'?\n\n")

	fmt.Fprintf(w, "# WRONG: Mixed shorthand and override without consistency\n")
	fmt.Fprintf(w, "bar build make focus method=branch steps --subject \"text\"\n")
	fmt.Fprintf(w, "# Error: after key=value override, all remaining tokens must be key=value\n\n")

	fmt.Fprintf(w, "# WRONG: Both --subject and stdin provided\n")
	fmt.Fprintf(w, "echo \"text\" | bar build make --subject \"other text\"\n")
	fmt.Fprintf(w, "# Error: cannot provide both --subject flag and stdin input\n")
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "**Generation instructions for LLMs:**\n\n")
	fmt.Fprintf(w, "When generating bar commands:\n")
	fmt.Fprintf(w, "1. **Start with the start symbol** `<command>` and expand top-down\n")

	// Get static token names for the instruction
	staticNames := make([]string, 0, len(grammar.Static.Profiles))
	for name := range grammar.Static.Profiles {
		slug := grammar.slugForToken(name)
		if slug == "" {
			slug = name
		}
		staticNames = append(staticNames, slug)
	}
	sort.Strings(staticNames)
	fmt.Fprintf(w, "2. **Always include a static token** (choose from: %s)\n", strings.Join(staticNames, ", "))

	fmt.Fprintf(w, "3. **Verify token counts** before outputting (scope ≤ 2, method ≤ 5, others ≤ 1)\n")
	fmt.Fprintf(w, "4. **Use slug format** for multi-word tokens (dashes, not spaces)\n")
	fmt.Fprintf(w, "5. **Check token names** against the Token Quick Reference section below\n")
	fmt.Fprintf(w, "6. **Do not add** comments, explanations, or text outside the grammar structure\n")
	fmt.Fprintf(w, "7. **Output only** valid bar command strings\n\n")
}

func renderTokenCheatSheet(w io.Writer, grammar *Grammar, compact bool) {
	fmt.Fprintf(w, "## Token Quick Reference\n\n")
	if !compact {
		fmt.Fprintf(w, "**At-a-glance list of all valid tokens by axis.** Use this to verify token names before diving into detailed descriptions below.\n\n")
	}

	// Tasks
	staticNames := make([]string, 0, len(grammar.Static.Profiles))
	for name := range grammar.Static.Profiles {
		slug := grammar.slugForToken(name)
		if slug == "" {
			slug = name
		}
		staticNames = append(staticNames, slug)
	}
	sort.Strings(staticNames)
	fmt.Fprintf(w, "**Static (required):** %s\n\n", strings.Join(staticNames, ", "))

	// Contract axes in canonical order
	orderedAxes := []string{"topology", "completeness", "scope", "method", "form", "channel", "directional"}

	for _, axisName := range orderedAxes {
		tokens, exists := grammar.Axes.Definitions[axisName]
		if !exists {
			continue
		}

		capacity := "0-1"
		if axisName == "scope" {
			capacity = "0-2"
		} else if axisName == "method" {
			capacity = "0-5"
		}

		tokenSlugs := make([]string, 0, len(tokens))
		for token := range tokens {
			slug := grammar.slugForToken(token)
			if slug == "" {
				slug = token
			}
			tokenSlugs = append(tokenSlugs, slug)
		}
		sort.Strings(tokenSlugs)

		fmt.Fprintf(w, "**%s (%s):** %s\n\n", strings.Title(axisName), capacity, strings.Join(tokenSlugs, ", "))
	}

	// Persona presets
	if len(grammar.Persona.Presets) > 0 {
		presetNames := make([]string, 0, len(grammar.Persona.Presets))
		for name := range grammar.Persona.Presets {
			slug := grammar.slugForToken(name)
			if slug == "" {
				slug = name
			}
			presetNames = append(presetNames, "persona="+slug)
		}
		sort.Strings(presetNames)
		fmt.Fprintf(w, "**Persona presets:** %s\n\n", strings.Join(presetNames, ", "))
	}

	// Persona axes
	personaAxes := []string{"voice", "audience", "tone", "intent"}
	for _, axisName := range personaAxes {
		var tokenList []string
		if axisName == "intent" {
			tokenList = grammar.Persona.Intent.AxisTokens["intent"]
		} else {
			tokenList = grammar.Persona.Axes[axisName]
		}
		if len(tokenList) == 0 {
			continue
		}

		tokenSlugs := make([]string, 0, len(tokenList))
		for _, token := range tokenList {
			slug := grammar.slugForToken(token)
			if slug == "" {
				slug = token
			}
			tokenSlugs = append(tokenSlugs, axisName+"="+slug)
		}
		sort.Strings(tokenSlugs)

		fmt.Fprintf(w, "**Persona %s:** %s\n\n", axisName, strings.Join(tokenSlugs, ", "))
	}

	if !compact {
		fmt.Fprintf(w, "---\n\n")
	}
}

func renderTokenCatalog(w io.Writer, grammar *Grammar, compact bool) {
	fmt.Fprintf(w, "## Token Catalog\n\n")

	// Tasks
	fmt.Fprintf(w, "### Tasks (required)\n\n")
	if !compact {
		fmt.Fprintf(w, "Pre-composed prompt strategies:\n\n")
	}
	fmt.Fprintf(w, "| Token | Label | Definition | Heuristics | Distinctions |\n")
	fmt.Fprintf(w, "|-------|-------|------------|------------|--------------|\n")

	staticNames := make([]string, 0, len(grammar.Static.Profiles))
	for name := range grammar.Static.Profiles {
		staticNames = append(staticNames, name)
	}
	sort.Strings(staticNames)

	for _, name := range staticNames {
		slug := grammar.slugForToken(name)
		if slug == "" {
			slug = name
		}
		label := grammar.TaskLabel(name)
		meta := grammar.TaskMetadataFor(name)
		definition, heuristics, distinctions := "", "", ""
		if meta != nil {
			definition = meta.Definition
			heuristics = strings.Join(meta.Heuristics, ", ")
			parts := make([]string, 0, len(meta.Distinctions))
			for _, d := range meta.Distinctions {
				parts = append(parts, d.Token+": "+d.Note)
			}
			distinctions = strings.Join(parts, "; ")
		}
		fmt.Fprintf(w, "| `%s` | %s | %s | %s | %s |\n", slug, label, definition, heuristics, distinctions)
	}
	fmt.Fprintf(w, "\n")

	// Contract axes in canonical order
	orderedAxes := []string{"completeness", "scope", "method", "form", "channel", "directional"}

	for _, axisName := range orderedAxes {
		tokens, exists := grammar.Axes.Definitions[axisName]
		if !exists {
			continue
		}

		capacity := "0-1"
		if axisName == "scope" {
			capacity = "0-2"
		} else if axisName == "method" {
			capacity = "0-5"
		}

		fmt.Fprintf(w, "### %s (%s token)\n\n", strings.Title(axisName), capacity)

		fmt.Fprintf(w, "| Token | Kanji | Label | Description | Heuristics | Distinctions |\n")
		fmt.Fprintf(w, "|------|-------|-------|-------------|------------|---------------|\n")

		tokenNames := make([]string, 0, len(tokens))
		for token := range tokens {
			tokenNames = append(tokenNames, token)
		}
		sort.Strings(tokenNames)

		if categoryOrder := grammar.Axes.CategoryOrder[axisName]; len(categoryOrder) > 0 {
			// Group tokens by semantic category in canonical order (ADR-0144).
			// categoryOrder is derived from grammar JSON — not hardcoded here.
			byCategory := make(map[string][]string)
			uncategorized := []string{}
			for _, token := range tokenNames {
				cat := grammar.AxisCategory(axisName, token)
				if cat == "" {
					uncategorized = append(uncategorized, token)
				} else {
					byCategory[cat] = append(byCategory[cat], token)
				}
			}
			for _, cat := range categoryOrder {
				catTokens := byCategory[cat]
				if len(catTokens) == 0 {
					continue
				}
				fmt.Fprintf(w, "| **%s** | | | | | |\n", cat)
				for _, token := range catTokens {
					desc := strings.TrimSpace(tokens[token])
					if desc == "" {
						desc = "(no description)"
					}
					slug := grammar.slugForToken(token)
					if slug == "" {
						slug = token
					}
					label := grammar.AxisLabel(axisName, token)
					kanji := grammar.AxisKanji(axisName, token)
					heuristics := axisTokenHeuristics(grammar, axisName, token)
					distinctions := axisTokenDistinctions(grammar, axisName, token)
					fmt.Fprintf(w, "| `%s` | %s | %s | %s | %s | %s |\n", slug, kanji, label, desc, heuristics, distinctions)
				}
			}
			for _, token := range uncategorized {
				desc := strings.TrimSpace(tokens[token])
				if desc == "" {
					desc = "(no description)"
				}
				slug := grammar.slugForToken(token)
				if slug == "" {
					slug = token
				}
				label := grammar.AxisLabel(axisName, token)
				kanji := grammar.AxisKanji(axisName, token)
				heuristics := axisTokenHeuristics(grammar, axisName, token)
				distinctions := axisTokenDistinctions(grammar, axisName, token)
				fmt.Fprintf(w, "| `%s` | %s | %s | %s | %s | %s |\n", slug, kanji, label, desc, heuristics, distinctions)
			}
		} else {
			for _, token := range tokenNames {
				desc := strings.TrimSpace(tokens[token])
				if desc == "" {
					desc = "(no description)"
				}
				slug := grammar.slugForToken(token)
				if slug == "" {
					slug = token
				}
				label := grammar.AxisLabel(axisName, token)
				kanji := grammar.AxisKanji(axisName, token)
				heuristics := axisTokenHeuristics(grammar, axisName, token)
				distinctions := axisTokenDistinctions(grammar, axisName, token)
				fmt.Fprintf(w, "| `%s` | %s | %s | %s | %s | %s |\n", slug, kanji, label, desc, heuristics, distinctions)
			}
		}
		fmt.Fprintf(w, "\n")

		if axisName == "directional" && !compact {
			fmt.Fprintf(w, "**Directional compass model:** The four primitive poles are:\n\n")
			fmt.Fprintf(w, "```\n")
			fmt.Fprintf(w, "         fog  (abstract / general)\n")
			fmt.Fprintf(w, "              ↑\n")
			fmt.Fprintf(w, "rog (reflect) ←——+——→ ong (act / extend)\n")
			fmt.Fprintf(w, "              ↓\n")
			fmt.Fprintf(w, "         dig  (concrete / specific)\n")
			fmt.Fprintf(w, "```\n\n")
			if desc := grammar.Axes.AxisDescriptions["directional"]; desc != "" {
				fmt.Fprintf(w, "%s\n\n", desc)
			}
			fmt.Fprintf(w, "**Compound directionals:** Primitive directional tokens can be combined ")
			fmt.Fprintf(w, "into compound tokens (e.g., `fly rog`, `fip rog`, `dip ong`, `dip bog`, `fip ong`). ")
			fmt.Fprintf(w, "A compound token merges the two directional pressures into a single constraint — ")
			fmt.Fprintf(w, "the compound counts as one directional token and does not exceed the axis cap. ")
			fmt.Fprintf(w, "Compound tokens appear in the table above. They are most easily discovered via ")
			fmt.Fprintf(w, "`bar shuffle --json` by inspecting the `directional` field in shuffled output.\n\n")
		}
	}
}

func renderPersonaSystem(w io.Writer, grammar *Grammar, compact bool) {
	fmt.Fprintf(w, "## Persona System\n\n")

	// Preset personas
	if len(grammar.Persona.Presets) > 0 {
		fmt.Fprintf(w, "### Preset Personas\n\n")
		if !compact {
			fmt.Fprintf(w, "Pre-configured combinations of voice, audience, and tone:\n\n")
		}
		fmt.Fprintf(w, "| Preset | Voice | Audience | Tone | Heuristics | Distinctions |\n")
		fmt.Fprintf(w, "|--------|-------|----------|------|------------|---------------|\n")

		presetNames := make([]string, 0, len(grammar.Persona.Presets))
		for name := range grammar.Persona.Presets {
			presetNames = append(presetNames, name)
		}
		sort.Strings(presetNames)

		for _, name := range presetNames {
			preset := grammar.Persona.Presets[name]

			voice := "-"
			if preset.Voice != nil && *preset.Voice != "" {
				voice = *preset.Voice
			}

			audience := "-"
			if preset.Audience != nil && *preset.Audience != "" {
				audience = *preset.Audience
			}

			tone := "-"
			if preset.Tone != nil && *preset.Tone != "" {
				tone = *preset.Tone
			}

			heuristics := personaTokenHeuristics(grammar, "presets", name)
			if heuristics == "" {
				heuristics = "-"
			}

			distinctions := personaTokenDistinctions(grammar, "presets", name)
			if distinctions == "" {
				distinctions = "-"
			}

			fmt.Fprintf(w, "| `%s` | %s | %s | %s | %s | %s |\n", name, voice, audience, tone, heuristics, distinctions)
		}
		fmt.Fprintf(w, "\n")
	}

	// Persona axes
	fmt.Fprintf(w, "### Persona Axes (for custom composition)\n\n")
	if !compact {
		fmt.Fprintf(w, "Build custom personas by combining individual axes:\n\n")
	}

	personaAxes := []string{"voice", "audience", "tone", "intent"}
	for _, axisName := range personaAxes {
		var tokenList []string
		if axisName == "intent" {
			tokenList = grammar.Persona.Intent.AxisTokens["intent"]
		} else {
			tokenList = grammar.Persona.Axes[axisName]
		}
		if len(tokenList) == 0 {
			continue
		}

		axisDocs := grammar.Persona.Docs[axisName]

		fmt.Fprintf(w, "**%s**:\n\n", strings.Title(axisName))

		tokenNames := make([]string, 0, len(tokenList))
		tokenNames = append(tokenNames, tokenList...)
		sort.Strings(tokenNames)

		fmt.Fprintf(w, "Options: ")
		slugs := make([]string, 0, len(tokenNames))
		for _, token := range tokenNames {
			slug := grammar.slugForToken(token)
			if slug == "" {
				slug = token
			}
			slugs = append(slugs, "`"+slug+"`")
		}
		fmt.Fprintf(w, "%s\n\n", strings.Join(slugs, ", "))

		// Show descriptions if available (skip in compact mode)
		if len(axisDocs) > 0 && !compact {
			fmt.Fprintf(w, "| Token | Description | Heuristics | Distinctions |\n")
			fmt.Fprintf(w, "|-------|-------------|------------|---------------|\n")
			for _, token := range tokenNames {
				slug := grammar.slugForToken(token)
				if slug == "" {
					slug = token
				}
				desc := axisDocs[token]
				if desc == "" {
					desc = "(no description)"
				}
				heuristics := personaTokenHeuristics(grammar, axisName, token)
				distinctions := personaTokenDistinctions(grammar, axisName, token)
				fmt.Fprintf(w, "| `%s` | %s | %s | %s |\n", slug, desc, heuristics, distinctions)
			}
			fmt.Fprintf(w, "\n")
		}
	}

	// Persona guidance for individual axes (ADR-0112, updated ADR-0156 T-8)
	fmt.Fprintf(w, "**Persona Guidance:**\n")
	fmt.Fprintf(w, "Guidance for specific persona tokens:\n\n")

	axesWithGuidance := []string{"voice", "audience", "tone", "intent"}
	for _, axisName := range axesWithGuidance {
		var tokenList []string
		if axisName == "intent" {
			tokenList = grammar.Persona.Intent.AxisTokens["intent"]
		} else {
			tokenList = grammar.Persona.Axes[axisName]
		}
		if len(tokenList) == 0 {
			continue
		}
		hasGuidance := false
		var guidedTokens []string
		for _, token := range tokenList {
			hint := personaTokenHeuristics(grammar, axisName, token)
			if hint != "" {
				hasGuidance = true
				slug := grammar.slugForToken(token)
				if slug == "" {
					slug = token
				}
				guidedTokens = append(guidedTokens, slug, hint)
			}
		}
		if hasGuidance {
			fmt.Fprintf(w, "*%s:*\n", strings.Title(axisName))
			for i := 0; i < len(guidedTokens); i += 2 {
				fmt.Fprintf(w, "- `%s`: %s\n", guidedTokens[i], guidedTokens[i+1])
			}
			fmt.Fprintf(w, "\n")
		}
	}
}

func renderCompositionRules(w io.Writer, grammar *Grammar, compact bool) {
	fmt.Fprintf(w, "## Composition Rules\n\n")

	if compact {
		fmt.Fprintf(w, "- Order: see Grammar Architecture\n")
		fmt.Fprintf(w, "- Caps: %s\n", softCapSummary(grammar))
		if len(grammar.Hierarchy.AxisIncompatibilities) > 0 {
			fmt.Fprintf(w, "- Incompatibilities exist (see full reference)\n")
		}
		fmt.Fprintf(w, "\n")
		return
	}

	fmt.Fprintf(w, "### Token Ordering Constraints\n\n")
	fmt.Fprintf(w, "1. Tokens must appear in the order specified in Grammar Architecture\n")
	fmt.Fprintf(w, "2. Skip stages with sentinels: `//next` (skip current) or `//:stage` (jump to stage)\n")
	fmt.Fprintf(w, "3. After the first `key=value`, all remaining tokens must be `key=value`\n\n")

	fmt.Fprintf(w, "### Soft Caps\n\n")
	if len(grammar.Hierarchy.AxisSoftCaps) > 0 {
		for _, axisName := range []string{"scope", "method", "completeness", "form", "channel", "directional"} {
			if cap, exists := grammar.Hierarchy.AxisSoftCaps[axisName]; exists {
				fmt.Fprintf(w, "- **%s**: maximum %d token(s)\n", strings.Title(axisName), cap)
			}
		}
	} else {
		fmt.Fprintf(w, "- Scope: maximum %d tokens\n", grammar.AxisSoftCap("scope"))
		fmt.Fprintf(w, "- Method: maximum 5 tokens\n")
		fmt.Fprintf(w, "- Other axes: maximum 1 token each\n")
	}
	fmt.Fprintf(w, "\n")

	fmt.Fprintf(w, "### General Guidance\n\n")
	fmt.Fprintf(w, "**More tokens does not equal better prompts.** The clearest prompts often use fewer tokens.\n\n")
	fmt.Fprintf(w, "- Prefer 2-4 tokens for straightforward tasks\n")
	fmt.Fprintf(w, "- Use 5+ tokens only when the task genuinely requires multiple dimensions\n")
	fmt.Fprintf(w, "- Example: A simple extraction task needs only `pull` + persona. A complex persona + method + channel combination may need more.\n\n")

	fmt.Fprintf(w, "### Incompatibilities\n\n")
	fmt.Fprintf(w, "Certain token combinations are not allowed or produce low-quality results:\n\n")

	fmt.Fprintf(w, "**Output-exclusive conflicts:**\n")
	fmt.Fprintf(w, "Channel tokens are delivery-mechanism tokens — each mandates a distinct delivery target. ")
	fmt.Fprintf(w, "Up to three channel tokens may appear per prompt; each is satisfied independently. ")
	fmt.Fprintf(w, "Format-shaping channels (svg, gherkin, shellscript, code, diagram) produce contradictory instructions when combined — use at most one format-shaping channel.\n\n")

	fmt.Fprintf(w, "**Prose-form conflicts:**\n")
	fmt.Fprintf(w, "Form tokens that produce structured prose layouts conflict with channels that mandate a fixed non-prose or DSL-only output format. ")
	fmt.Fprintf(w, "The general rule: if a form token requires prose blocks (paragraphs, columns, labeled sections) and the channel produces only markup or DSL syntax, the form has no valid rendering target.\n\n")
	fmt.Fprintf(w, "Prose-layout forms (non-exhaustive): `case`, `formats`, `walkthrough`, `scaffold`, `faq`, `table`, `taxonomy`, `visual`, `variants`, `checklist`, `actions`, `ghost`, `twin`, `prep`, `vet`, `cards`, `spike`, `cocreate`, `contextualise`\n\n")
	fmt.Fprintf(w, "DSL/markup-only channels (no prose slot): `svg`, `gherkin`, `shellscript`, `code`, `diagram`\n\n")
	fmt.Fprintf(w, "Partially-prose channels (may hold prose-form content in appropriate sections): `html`, `presenterm`, `adr`, `codetour`, `notebook`\n\n")
	fmt.Fprintf(w, "Resolution: when a prose-layout form and a DSL-only channel co-occur, place the form content as a prose block before or after the channel artifact. Do not attempt to embed prose structure inside DSL syntax.\n\n")
	fmt.Fprintf(w, "**Presentation-persona + technical-channel conflicts:**\n")
	fmt.Fprintf(w, "Persona presets that establish a presentation or executive register (`executive_brief`, `designer_to_pm`, `stakeholder_facilitator`) ")
	fmt.Fprintf(w, "conflict with channels that produce technical-only output (`code`, `shellscript`, `codetour`). ")
	fmt.Fprintf(w, "These personas expect prose narrative; technical-output channels produce no prose. ")
	fmt.Fprintf(w, "Resolution: use a prose channel (`plain`, `slack`, `remote`, `agent`) when a presentation persona is active, or use the technical channel without a presentation persona.\n\n")

	fmt.Fprintf(w, "**Precedence Examples:**\n")
	fmt.Fprintf(w, "General precedence rules are documented in the Reference Key. Here are practical examples:\n\n")
	fmt.Fprintf(w, "- `svg` + `test` form → SVG visualization of test structure\n")
	fmt.Fprintf(w, "- `codetour` + `plan` task → Plan as CodeTour navigation steps\n")
	fmt.Fprintf(w, "- `appreciate` intent + `pick` task → Intent ignored, pick proceeds\n")
	fmt.Fprintf(w, "- `test` form + `plan` task → Plan becomes test plan/acceptance criteria\n")
	fmt.Fprintf(w, "- `ladder` form + `adr` channel + `pull` task → Channel wins; form acts as content lens. ladder reframes the extraction as a hierarchical scaffold within the ADR structure rather than blocking the combination.\n")
	fmt.Fprintf(w, "  Form-as-lens rule: when a form token cannot literally compose with a channel token, the form becomes a content lens that shapes the conceptual organization within the channel's format. The channel defines output format; the form describes what to emphasize and how to structure ideas within it.\n\n")

	fmt.Fprintf(w, "**Token Guidance:**\n")
	fmt.Fprintf(w, "Key distinctions for commonly confused tokens (from structured metadata):\n\n")

	// Render key distinctions from structured axis token metadata (ADR-0155 T-10)
	axesWithMetadata := []string{"form", "method", "channel", "directional", "completeness", "scope", "topology"}
	for _, axisName := range axesWithMetadata {
		tokens, exists := grammar.Axes.Definitions[axisName]
		if !exists {
			continue
		}
		tokenNames := make([]string, 0, len(tokens))
		for token := range tokens {
			tokenNames = append(tokenNames, token)
		}
		sort.Strings(tokenNames)
		headerPrinted := false
		for _, token := range tokenNames {
			meta := grammar.AxisMetadataFor(axisName, token)
			if meta == nil || len(meta.Distinctions) == 0 {
				continue
			}
			if !headerPrinted {
				fmt.Fprintf(w, "*%s:*\n", strings.Title(axisName))
				headerPrinted = true
			}
			for _, d := range meta.Distinctions {
				fmt.Fprintf(w, "- `%s` vs `%s`: %s\n", token, d.Token, d.Note)
			}
		}
		if headerPrinted {
			fmt.Fprintf(w, "\n")
		}
	}

	fmt.Fprintf(w, "\n")

	fmt.Fprintf(w, "**Grammar-enforced restrictions:**\n")
	hasEnforced := false
	for _, conflicts := range grammar.Hierarchy.AxisIncompatibilities {
		for _, tokens := range conflicts {
			if len(tokens) > 0 {
				hasEnforced = true
				break
			}
		}
		if hasEnforced {
			break
		}
	}
	if hasEnforced {
		for axis1, conflicts := range grammar.Hierarchy.AxisIncompatibilities {
			for axis2, tokens := range conflicts {
				for _, token := range tokens {
					fmt.Fprintf(w, "- Tokens from `%s` cannot be used with `%s` token `%s`\n", axis1, axis2, token)
				}
			}
		}
	} else {
		fmt.Fprintf(w, "None currently. All documented incompatibilities (channel+task, form+completeness, "+
			"channel+audience) are advisory only — the grammar permits them but guidance notes in "+
			"\"Guidance for specific tokens\" above apply. Grammar restrictions enforce only axis "+
			"capacity limits (one form, one directional, up to %d channels, etc.).\n", grammar.AxisSoftCap("channel"))
	}
	fmt.Fprintf(w, "\n")

	// ADR-0227: pairwise token compositions — activate COMPOSITION RULES section in rendered prompt.
	if len(grammar.Compositions) > 0 {
		fmt.Fprintf(w, "### Pairwise Token Compositions (ADR-0227)\n\n")
		fmt.Fprintf(w, "When specific method token pairs co-appear in a `bar build` command, the rendered prompt\n")
		fmt.Fprintf(w, "gains a `=== COMPOSITION RULES ===` section (after CONSTRAINTS, before PERSONA) containing\n")
		fmt.Fprintf(w, "additional rules that govern the combined behavior. This section is injected automatically —\n")
		fmt.Fprintf(w, "no extra token is needed.\n\n")
		fmt.Fprintf(w, "Active compositions (from grammar):\n\n")
		for _, comp := range grammar.Compositions {
			fmt.Fprintf(w, "**%s** (tokens: %s)\n", comp.Name, strings.Join(comp.Tokens, " + "))
			// Emit first sentence of prose as a summary.
			prose := strings.TrimSpace(comp.Prose)
			if idx := strings.Index(prose, ". "); idx > 0 && idx < 200 {
				prose = prose[:idx+1]
			} else if len(prose) > 200 {
				prose = prose[:200] + "…"
			}
			fmt.Fprintf(w, "%s\n\n", prose)
		}
	}
}

// maxTokenHeuristics is how many heuristic phrases a table cell in `bar help llm`
// shows per token. `bar help token` lists every stored heuristic, so this cap only
// shapes the tables, where the strongest phrases must come first.
const maxTokenHeuristics = 5

// axisTokenHeuristics returns the heuristic trigger phrases for an axis token as a
// semicolon-joined string. ADR-0155 T-10.
func axisTokenHeuristics(grammar *Grammar, axis, token string) string {
	meta := grammar.AxisMetadataFor(axis, token)
	if meta != nil && len(meta.Heuristics) > 0 {
		// Cap heuristics (maxTokenHeuristics) to keep table cells manageable.
		h := meta.Heuristics
		if len(h) > maxTokenHeuristics {
			h = h[:maxTokenHeuristics]
		}
		return strings.Join(h, "; ")
	}
	return ""
}

// axisTokenDistinctions returns the distinction tokens for an axis token as a
// "vs token; vs token" string. ADR-0155 T-10.
func axisTokenDistinctions(grammar *Grammar, axis, token string) string {
	meta := grammar.AxisMetadataFor(axis, token)
	if meta == nil || len(meta.Distinctions) == 0 {
		return ""
	}
	parts := make([]string, 0, len(meta.Distinctions))
	for _, d := range meta.Distinctions {
		parts = append(parts, "vs "+d.Token)
	}
	return strings.Join(parts, "; ")
}

// personaTokenHeuristics returns the heuristic trigger phrases for a persona token as a
// semicolon-joined string. ADR-0156.
func personaTokenHeuristics(grammar *Grammar, axis, token string) string {
	meta := grammar.PersonaMetadataFor(axis, token)
	if meta != nil && len(meta.Heuristics) > 0 {
		h := meta.Heuristics
		if len(h) > maxTokenHeuristics {
			h = h[:maxTokenHeuristics]
		}
		return strings.Join(h, "; ")
	}
	return ""
}

// personaTokenDistinctions returns the distinction tokens for a persona token as a
// "vs token; vs token" string. ADR-0156.
func personaTokenDistinctions(grammar *Grammar, axis, token string) string {
	meta := grammar.PersonaMetadataFor(axis, token)
	if meta == nil || len(meta.Distinctions) == 0 {
		return ""
	}
	parts := make([]string, 0, len(meta.Distinctions))
	for _, d := range meta.Distinctions {
		parts = append(parts, "vs "+d.Token)
	}
	return strings.Join(parts, "; ")
}

// renderUsagePatterns generates hardcoded usage pattern examples.
// SYNC_CHECK: When adding patterns, ensure all tokens exist in axisConfig.py.
// VALIDATION: TestLLMHelpUsagePatternsTokensExist validates these tokens.
// Related: .opencode/skills/bar-workflow/skill.md references these patterns.
func renderUsagePatterns(w io.Writer, grammar *Grammar, compact bool) {
	if compact {
		// Skip usage patterns in compact mode
		return
	}
	fmt.Fprintf(w, "## Usage Patterns by Task Type\n\n")
	fmt.Fprintf(w, "**Important**: These examples illustrate common composition patterns to help you understand\n")
	fmt.Fprintf(w, "how tokens combine across axes. They are **reference material for learning grammar and syntax**,\n")
	fmt.Fprintf(w, "not an exhaustive catalog of valid approaches.\n\n")
	fmt.Fprintf(w, "**LLMs should use their own reasoning** to discover appropriate token combinations by:\n")
	fmt.Fprintf(w, "- Consulting the Token Catalog for available tokens and their meanings\n")
	fmt.Fprintf(w, "- Applying the Token Selection Heuristics to the specific request\n")
	fmt.Fprintf(w, "- Composing novel combinations that fit the user's actual needs\n\n")
	fmt.Fprintf(w, "These patterns show **how** tokens work together, not **which** combinations to use.\n")
	fmt.Fprintf(w, "The full token space supports many more combinations than shown here.\n\n")
	fmt.Fprintf(w, "---\n\n")

	for _, p := range grammar.Patterns {
		fmt.Fprintf(w, "### %s\n\n", p.Title)
		fmt.Fprintf(w, "%s\n\n", p.Desc)
		fmt.Fprintf(w, "**Pattern:**\n```bash\n%s\n```\n\n", p.Command)
		fmt.Fprintf(w, "**Example:**\n```bash\n%s\n```\n\n", p.Example)
	}
}

func renderStarterPacks(w io.Writer, grammar *Grammar, compact bool) {
	if len(grammar.StarterPacks) == 0 {
		return
	}
	fmt.Fprintf(w, "## Starter Packs\n\n")
	fmt.Fprintf(w, "Starter packs map a task framing to a suggested `bar build` command.\n")
	fmt.Fprintf(w, "Run `bar starter <name>` to print the command, or `bar starter list` to see all packs.\n")
	fmt.Fprintf(w, "The output is pipeable: `$(bar starter debug) --subject \"my problem\"`.\n\n")
	if !compact {
		fmt.Fprintf(w, "| Pack | Task framing | Suggested command |\n")
		fmt.Fprintf(w, "|------|-------------|-------------------|\n")
		for _, p := range grammar.StarterPacks {
			fmt.Fprintf(w, "| `%s` | %s | `%s` |\n", p.Name, p.Framing, p.Command)
		}
	} else {
		for _, p := range grammar.StarterPacks {
			fmt.Fprintf(w, "- `%s`: %s → `%s`\n", p.Name, p.Framing, p.Command)
		}
	}
	fmt.Fprintf(w, "\n")
}

// renderAxisTokenHeuristics appends per-token heuristic trigger phrases for an axis
// below an already-rendered heading. Source: grammar.Axes.Metadata[axis] (ADR-0155).
func renderAxisTokenHeuristics(w io.Writer, axisMetadata map[string]TaskMetadata) {
	if len(axisMetadata) == 0 {
		return
	}
	tokens := make([]string, 0, len(axisMetadata))
	for tok := range axisMetadata {
		tokens = append(tokens, tok)
	}
	sort.Strings(tokens)
	for _, tok := range tokens {
		meta := axisMetadata[tok]
		if len(meta.Heuristics) == 0 {
			continue
		}
		phrases := make([]string, len(meta.Heuristics))
		for i, h := range meta.Heuristics {
			phrases[i] = h
		}
		fmt.Fprintf(w, "- **%s**: %s\n", tok, strings.Join(phrases, ", "))
	}
	fmt.Fprintf(w, "\n")
}

// renderTopologyCrossAxisComposition renders composition rules for topology tokens
// from grammar.Axes.CrossAxisComposition["topology"] (ADR-0085 C22).
func renderTopologyCrossAxisComposition(w io.Writer, grammar *Grammar) {
	topoCAC, ok := grammar.Axes.CrossAxisComposition["topology"]
	if !ok || len(topoCAC) == 0 {
		return
	}
	tokens := make([]string, 0, len(topoCAC))
	for tok := range topoCAC {
		tokens = append(tokens, tok)
	}
	sort.Strings(tokens)
	for _, tok := range tokens {
		pairsByAxis := topoCAC[tok]
		axes := make([]string, 0, len(pairsByAxis))
		for ax := range pairsByAxis {
			axes = append(axes, ax)
		}
		sort.Strings(axes)
		for _, ax := range axes {
			pair := pairsByAxis[ax]
			if len(pair.Natural) > 0 {
				backticked := make([]string, len(pair.Natural))
				for i, n := range pair.Natural {
					backticked[i] = "`" + n + "`"
				}
				fmt.Fprintf(w, "- **`%s`** natural with %s: %s\n", tok, ax, strings.Join(backticked, ", "))
			}
			keys := make([]string, 0, len(pair.Cautionary))
			for k := range pair.Cautionary {
				keys = append(keys, k)
			}
			sort.Strings(keys)
			for _, partnerTok := range keys {
				note := pair.Cautionary[partnerTok]
				fmt.Fprintf(w, "- **`%s` + `%s`**: %s\n", tok, partnerTok, note)
			}
		}
	}
	fmt.Fprintf(w, "\n")
}

// renderRoutingConceptSection renders a "Choosing X" routing guide section
// dynamically from grammar.Axes.RoutingConcept for the given axis (ADR-0146 Phase 2).
// Tokens sharing the same concept phrase are grouped into a single bullet.
func renderRoutingConceptSection(w io.Writer, heading string, axisTokenConcepts map[string]string) {
	if len(axisTokenConcepts) == 0 {
		return
	}
	fmt.Fprintf(w, "### %s\n\n", heading)

	// Group tokens by shared concept phrase, preserving insertion order via sorted concepts.
	conceptToTokens := make(map[string][]string)
	for token, concept := range axisTokenConcepts {
		conceptToTokens[concept] = append(conceptToTokens[concept], token)
	}
	// Sort concepts for deterministic output.
	concepts := make([]string, 0, len(conceptToTokens))
	for c := range conceptToTokens {
		concepts = append(concepts, c)
	}
	sort.Strings(concepts)

	for _, concept := range concepts {
		tokens := conceptToTokens[concept]
		sort.Strings(tokens)
		backticked := make([]string, len(tokens))
		for i, t := range tokens {
			backticked[i] = "`" + t + "`"
		}
		fmt.Fprintf(w, "- **%s** → %s\n", concept, strings.Join(backticked, ", "))
	}
	fmt.Fprintf(w, "\n")
}

func renderTokenSelectionHeuristics(w io.Writer, grammar *Grammar, compact bool) {
	if compact {
		// Skip heuristics in compact mode
		return
	}
	fmt.Fprintf(w, "## Token Selection Heuristics\n\n")

	fmt.Fprintf(w, "### Choosing Workflow Structure\n\n")
	fmt.Fprintf(w, "Before selecting tokens, apply this gate:\n\n")
	fmt.Fprintf(w, "**Gate: Do I need to explore before I can plan?**\n")
	fmt.Fprintf(w, "Ask: \"Can I name at least two independent areas I would need to investigate before my plan would be trustworthy?\" Record your answer before proceeding.\n\n")
	fmt.Fprintf(w, "- If **no** and the task fits one step → pick tokens and run `bar build`\n")
	fmt.Fprintf(w, "- If **no** and the task fits a multi-step pattern → run `bar help llm --section sequences`, produce an explicit fit-check naming why the sequence's canonical step structure matches your task, then proceed\n")
	fmt.Fprintf(w, "- If **yes** → run `bar help dispatch` and follow the dispatch protocol. A transcript where the gate answer was yes but the agent ran `bar help dispatch` and then proceeded to a named sequence or single `bar build` without dispatching has not followed this gate — reading the protocol is not sufficient; the dispatch structure must be executed.\n\n")
	fmt.Fprintf(w, "The gate answer (\"yes\" or \"no\") must appear in the transcript before any `bar build` or `bar sequence show` call — a transcript where no gate answer appears has not applied this heuristic.\n\n")

	// "Choosing Task" routing is carried by the Token Catalog's heuristics[] metadata.

	fmt.Fprintf(w, "### Choosing Persona\n\n")
	fmt.Fprintf(w, "- **Known audience**: prefer explicit `audience=` token over presets when the task specifies who you are talking to (e.g., 'explain to an engineering manager' → `voice=as-programmer audience=to-managers`, not `persona=peer_engineer_explanation`)\n")
	fmt.Fprintf(w, "- **Presets are shortcuts** for common pairings — verify the preset's audience matches the actual target before using\n")
	fmt.Fprintf(w, "- **Non-technical audience** (manager, PM, executive, CEO, stakeholder, team) → check `audience=to-managers`, `audience=to-product-manager`, `audience=to-ceo`, `audience=to-stakeholders`, `audience=to-team`\n")
	fmt.Fprintf(w, "- **Technical peer audience** → presets like `persona=peer_engineer_explanation`, `persona=teach_junior_dev` work well\n")
	fmt.Fprintf(w, "- **Cross-functional communication** → `persona=stakeholder_facilitator` (as-facilitator to-stakeholders) or compose `voice=` + `audience=` explicitly\n")
	fmt.Fprintf(w, "- **voice=** (speaker identity: output FROM a role), **tone=** (emotional register: HOW delivered), **audience=** (target reader: output TO a person), **intent=** (communication purpose: WHY addressing the audience) — consult the Persona System section for per-token trigger phrases\n\n")

	// Choosing Topology — rendered dynamically from AXIS_KEY_TO_ROUTING_CONCEPT (ADR-0236)
	// Heuristics rendered from grammar.Axes.Metadata (ADR-0155 SSOT).
	// Cross-axis composition rules rendered from CROSS_AXIS_COMPOSITION (ADR-0085 C22).
	renderRoutingConceptSection(w, "Choosing Topology", grammar.Axes.RoutingConcept["topology"])
	renderAxisTokenHeuristics(w, grammar.Axes.Metadata["topology"])
	renderTopologyCrossAxisComposition(w, grammar)
	fmt.Fprintf(w, "### Choosing Completeness\n\n")
	fmt.Fprintf(w, "- **Depth-oriented tasks** (`probe`, `sim`): prefer `deep` or `full` completeness. `minimal` and `gist` reduce analytical value — probe's purpose is surfacing structure and implications (needs depth); sim's narrative arc requires space to develop. Exception: explicit user brevity signals (\"quickly\", \"brief overview\", \"just a sketch\") override this default — honor the user's stated intent.\n")
	fmt.Fprintf(w, "- **Extraction tasks** (`pull`, `sort`, `diff`): any completeness level works; match to how much of the source you want covered.\n")
	fmt.Fprintf(w, "- **Action tasks** (`fix`, `make`, `plan`): `full` or `deep` for thorough output; `skim` or `gist` for quick drafts.\n")
	fmt.Fprintf(w, "- **Compound directionals** with `gist`/`skim`: see \"Choosing Directional\" — this combination is also score-reducing.\n")
	fmt.Fprintf(w, "- **Allocate depth by a named score** → `ration` (spend coverage depth in proportion to a situational score you name — e.g. stakes = consequence × uncertainty, or subject contour; deepest where the score is highest, minimal on the low-scoring tail)\n\n")

	// Choosing Scope — rendered dynamically from AXIS_KEY_TO_ROUTING_CONCEPT (ADR-0146 Phase 2)
	renderRoutingConceptSection(w, "Choosing Scope", grammar.Axes.RoutingConcept["scope"])

	// Choosing Method — rendered dynamically from AXIS_KEY_TO_ROUTING_CONCEPT (same pattern as scope/form)
	renderRoutingConceptSection(w, "Choosing Method", grammar.Axes.RoutingConcept["method"])

	fmt.Fprintf(w, "**For detailed differentiation guidance** on similar methods, see each token's distinctions field in the Token Catalog.\n\n")
	fmt.Fprintf(w, "**Sequencing-class methods:** Some method tokens do not merely shape analytical style — they impose pre-flight ordering constraints that determine what must exist or be executed *before* implementation begins. Read each selected method token's description carefully: if it specifies that a structure must exist before code, or that artifacts must be run before reasoning about their outcomes, treat that as a gate rather than a style guideline. Satisfying the precondition is part of executing the token correctly.\n\n")

	// Choosing Form — rendered dynamically from AXIS_KEY_TO_ROUTING_CONCEPT (ADR-0146 Phase 2)
	renderRoutingConceptSection(w, "Choosing Form", grammar.Axes.RoutingConcept["form"])

	fmt.Fprintf(w, "### Choosing Directional\n\n")
	fmt.Fprintf(w, "- **Compound directionals** (fig, bog, fly ong, fly bog, fip bog, dip bog, etc.) span multiple dimensions simultaneously and require space to resolve. Avoid pairing them with `gist` or `skim` completeness — the multi-directional coverage cannot be expressed in a brief summary. Use `full` or `deep` completeness when selecting compound directionals.\n")
	fmt.Fprintf(w, "- **Primitive directionals** (dig, rog, ong, jog) work at any completeness level. Exception: `fog` requires sufficient breadth — avoid pairing with `skim` or `gist`.\n\n")

	renderCrossAxisComposition(w, grammar)
}

// renderCrossAxisComposition renders the "Choosing Channel" section from CROSS_AXIS_COMPOSITION
// data (ADR-0147). Lists natural combinations per channel/form token, then cautionary warnings.
// Audience tokens use audience=token form so TestLLMHelpHeuristicsTokensExist skips them
// (persona tokens are not in grammar.Axes.Definitions).
func renderCrossAxisComposition(w io.Writer, grammar *Grammar) {
	cac := grammar.Axes.CrossAxisComposition
	if len(cac) == 0 {
		return
	}

	fmt.Fprintf(w, "### Choosing Channel\n\n")

	partnerAxes := []string{"task", "topology", "completeness", "audience", "channel", "form", "directional", "method", "tone", "persona_preset"}

	for _, axisA := range []string{"channel", "form", "completeness", "method", "tone"} {
		byToken, ok := cac[axisA]
		if !ok {
			continue
		}
		tokens := make([]string, 0, len(byToken))
		for tok := range byToken {
			tokens = append(tokens, tok)
		}
		sort.Strings(tokens)

		for _, tokenA := range tokens {
			pairsByAxisB := byToken[tokenA]

			var naturalParts []string
			for _, axisB := range partnerAxes {
				pair, ok := pairsByAxisB[axisB]
				if !ok || len(pair.Natural) == 0 {
					continue
				}
				var backticks []string
				for _, n := range pair.Natural {
					if axisB == "audience" {
						backticks = append(backticks, fmt.Sprintf("`audience=%s`", n))
					} else if axisB == "persona_preset" {
						backticks = append(backticks, fmt.Sprintf("`persona=%s`", n))
					} else {
						backticks = append(backticks, fmt.Sprintf("`%s`", n))
					}
				}
				naturalParts = append(naturalParts, fmt.Sprintf("%s: %s", axisB, strings.Join(backticks, ", ")))
			}

			var cautionaryLines []string
			for _, axisB := range partnerAxes {
				pair, ok := pairsByAxisB[axisB]
				if !ok || len(pair.Cautionary) == 0 {
					continue
				}
				keys := make([]string, 0, len(pair.Cautionary))
				for k := range pair.Cautionary {
					keys = append(keys, k)
				}
				sort.Strings(keys)
				for _, tok := range keys {
					warning := pair.Cautionary[tok]
					if axisB == "audience" {
						cautionaryLines = append(cautionaryLines, fmt.Sprintf("  - `audience=%s` — %s", tok, warning))
					} else if axisB == "persona_preset" {
						cautionaryLines = append(cautionaryLines, fmt.Sprintf("  - `persona=%s` — %s", tok, warning))
					} else {
						cautionaryLines = append(cautionaryLines, fmt.Sprintf("  - `%s` — %s", tok, warning))
					}
				}
			}

			if len(naturalParts) == 0 && len(cautionaryLines) == 0 {
				continue
			}

			qualifier := ""
			switch axisA {
			case "form":
				qualifier = " (form)"
			case "completeness":
				qualifier = " (completeness)"
			case "method":
				qualifier = " (method)"
			case "tone":
				qualifier = " (tone)"
			}
			if len(naturalParts) > 0 {
				fmt.Fprintf(w, "**`%s`**%s: natural: %s\n", tokenA, qualifier, strings.Join(naturalParts, "; "))
			} else {
				fmt.Fprintf(w, "**`%s`**%s:\n", tokenA, qualifier)
			}
			if len(cautionaryLines) > 0 {
				fmt.Fprintf(w, "- Cautionary:\n")
				for _, line := range cautionaryLines {
					fmt.Fprintf(w, "%s\n", line)
				}
			}
			fmt.Fprintf(w, "\n")
		}
	}
}

func renderAdvancedFeatures(w io.Writer, compact bool) {
	if compact {
		fmt.Fprintf(w, "## Advanced Features\n\n")
		fmt.Fprintf(w, "- `bar shuffle`: Random token generation\n")
		fmt.Fprintf(w, "- `bar build --seed-words N [--seed S]`: inject N random concrete nouns as a lateral creative seed (opt-in, default 0)\n")
		fmt.Fprintf(w, "- `bar build` (default; `--fetch` opts out): inline every active token definition and composition rule instead of `bar help` fetch hints; output is paged, and each page ends with the exact `Next:` command (`bar build --page N --id ID --after CODE`); run one page per command, since each code is printed only on the page before (opt-in, default off)\n")
		fmt.Fprintf(w, "- Compare mode (edge case — grammar exploration only): `axis=tok1,tok2` generates N independent prompts side-by-side; do not use as a substitute for picking a token\n")
		fmt.Fprintf(w, "- `--json`, `--output`, `--input`: Output options\n")
		fmt.Fprintf(w, "- `//next`, `//:stage`: Skip sentinels\n\n")
		return
	}
	fmt.Fprintf(w, "## Advanced Features\n\n")

	fmt.Fprintf(w, "### Shuffle for Exploration\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar shuffle [--seed N] [--include axes] [--exclude axes] [--fill 0.0-1.0]\n")
	fmt.Fprintf(w, "```\n\n")
	fmt.Fprintf(w, "Generate random token combinations for exploring the grammar space.\n\n")

	fmt.Fprintf(w, "### Lateral Creative Seed\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar build <tokens>... --seed-words N [--seed S]\n")
	fmt.Fprintf(w, "```\n\n")
	fmt.Fprintf(w, "Opt-in (default 0 = off). Injects N random concrete nouns into a LATERAL SEED\n")
	fmt.Fprintf(w, "section as an oblique creative prompt — useful for brainstorming or breaking out\n")
	fmt.Fprintf(w, "of a rut. Pair with `--seed S` for a reproducible selection; the resolved seed is\n")
	fmt.Fprintf(w, "echoed to stderr so an auto-generated run can be replayed. One word gives a focused\n")
	fmt.Fprintf(w, "metaphor; two or three force combinatorial associations (above ~3 tips into noise).\n\n")

	fmt.Fprintf(w, "### Embedded Definitions\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar build <tokens>...          # definitions inline (default)\n")
	fmt.Fprintf(w, "bar build <tokens>... --fetch  # bar help fetch hints instead\n")
	fmt.Fprintf(w, "```\n\n")
	fmt.Fprintf(w, "On by default. With `--fetch` the build output instead lists each token and composition with a\n")
	fmt.Fprintf(w, "`bar help token` / `bar help composition` fetch hint and an instruction to load them. By\n")
	fmt.Fprintf(w, "default the output carries a TOKEN\n")
	fmt.Fprintf(w, "DEFINITIONS section and the full text of every active composition inline, with no fetch\n")
	fmt.Fprintf(w, "hints. The output is much larger, so it is delivered in pages of at most about 20KB, split\n")
	fmt.Fprintf(w, "at whole definitions and compositions; a definition longer than that is cut at a sentence\n")
	fmt.Fprintf(w, "boundary into parts named `name@2`, `name@3`.\n\n")
	fmt.Fprintf(w, "Page 1 carries the request, axes, token list, format and interpretation sections first, then\n")
	fmt.Fprintf(w, "as many definitions as fit. Every later page starts with `--- Page N of M begins ---`, and a\n")
	fmt.Fprintf(w, "page counts as loaded only when one tool result holds both that line and the page's last line.\n")
	fmt.Fprintf(w, "Every page except the last ends with a `Remaining (not loaded):`\n")
		fmt.Fprintf(w, "line and the exact `Next:` command; the last page says everything is loaded. Run each `Next:`\n")
	fmt.Fprintf(w, "command until that final line appears, one page per command: each `Next:` line ends with\n")
	fmt.Fprintf(w, "`--after CODE`, a continuation code printed only on the page before, so a page cannot be\n")
	fmt.Fprintf(w, "fetched until the page before it has been read, and chaining several pages in one command\n")
	fmt.Fprintf(w, "fails (a request with a missing or wrong code prints an error and no page text). The short\n")
	fmt.Fprintf(w, "form `bar build --page N --id ID --after CODE` needs no tokens or subject (the build is\n")
	fmt.Fprintf(w, "saved under its id); when state is disabled the `Next:` line carries the full original\n")
	fmt.Fprintf(w, "command with `--page N --after CODE`. Prefer the default where loading definitions\n")
	fmt.Fprintf(w, "separately works.\n\n")

	fmt.Fprintf(w, "### Compare Mode (Edge Case)\n\n")
	fmt.Fprintf(w, "Compare mode is a grammar exploration tool — use it when you want to learn what a\n")
	fmt.Fprintf(w, "token does, not as a way to generate better responses. For normal prompts, pick a\n")
	fmt.Fprintf(w, "single token per axis. Do not use compare mode as a substitute for token selection.\n\n")
	fmt.Fprintf(w, "Place comma-separated values on exactly one axis to generate a comparison prompt:\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar build probe method=diagnose,mapping --subject \"my system\"\n")
	fmt.Fprintf(w, "bar build show directional=fog,dig --subject \"this design\"\n")
	fmt.Fprintf(w, "```\n\n")
	fmt.Fprintf(w, "The output contains N labeled sections, one per variant. Each section is a full\n")
	fmt.Fprintf(w, "independent prompt with all base tokens preserved — only the compared axis value\n")
	fmt.Fprintf(w, "differs. The LLM responds to each section separately without blending.\n\n")
	fmt.Fprintf(w, "**Rules:**\n")
	fmt.Fprintf(w, "- Only one axis may carry multiple values; a second multi-value axis is an error\n")
	fmt.Fprintf(w, "- Slugs are accepted: `directional=fog,fip-bog` resolves to canonical token names\n")
	fmt.Fprintf(w, "- When uncertain between tokens, use `bar suggest` or read distinctions — not compare mode\n\n")

	fmt.Fprintf(w, "### Output Formats\n\n")
	fmt.Fprintf(w, "- `--json`: Machine-readable contract output\n")
	fmt.Fprintf(w, "- `--output FILE`: Save to file\n")
	fmt.Fprintf(w, "- `--input FILE`: Read prompt from file\n\n")

	fmt.Fprintf(w, "### Skip Sentinels\n\n")
	fmt.Fprintf(w, "- `//next`: Skip current stage in token ordering\n")
	fmt.Fprintf(w, "- `//:static`: Jump directly to static stage\n")
	fmt.Fprintf(w, "- `//:completeness`: Jump directly to completeness stage\n\n")
}

func renderAutomationFlags(w io.Writer, compact bool) {
	if compact {
		fmt.Fprintf(w, "## Automation Flags\n\n")
		fmt.Fprintf(w, "- `--no-input`: TUI fast-fail in non-interactive contexts\n")
		fmt.Fprintf(w, "- `bar tui2 --command CMD`: seed Run Command field at launch\n")
		fmt.Fprintf(w, "- `--fixture PATH`: deterministic TUI snapshot for CI\n\n")
		return
	}
	fmt.Fprintf(w, "## Automation Flags\n\n")
	fmt.Fprintf(w, "These flags enable non-interactive and CI-friendly usage of `bar` surfaces.\n\n")

	fmt.Fprintf(w, "### `--no-input`\n\n")
	fmt.Fprintf(w, "Recognized by `bar tui` and `bar tui2`. When set, the command exits immediately\n")
	fmt.Fprintf(w, "with a non-zero status and a guidance message instead of launching the interactive TUI.\n")
	fmt.Fprintf(w, "Use this in scripts or CI pipelines where an interactive terminal is unavailable.\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar tui2 --no-input   # exits with guidance instead of launching the TUI\n")
	fmt.Fprintf(w, "bar tui  --no-input   # same for the original TUI\n")
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "### `bar tui2 --command CMD` (alias `--cmd`)\n\n")
	fmt.Fprintf(w, "Seeds the Run Command text field in `bar tui2` at launch time, keeping demos\n")
	fmt.Fprintf(w, "and CI fixture runs reproducible without manual typing.\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar tui2 --command \"pbcopy\"           # pre-fill clipboard copy command\n")
	fmt.Fprintf(w, "bar tui2 --cmd \"claude --model sonnet\" # alias form\n")
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "### `--fixture PATH`\n\n")
	fmt.Fprintf(w, "Runs `bar tui` or `bar tui2` in deterministic snapshot mode: renders the TUI\n")
	fmt.Fprintf(w, "at a fixed size, compares against stored expected output, and prints the view\n")
	fmt.Fprintf(w, "to stdout. No interactive terminal required. Intended for smoke tests and CI.\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar tui --grammar path/to/grammar.json --fixture path/to/fixture.json\n")
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "### `--plain`\n\n")
	fmt.Fprintf(w, "Recognized by `bar help tokens`. Emits one line per token with four tab-separated fields:\n\n")
	fmt.Fprintf(w, "```\n")
	fmt.Fprintf(w, "category:slug<TAB>label<TAB>heuristics<TAB>distinctions\n")
	fmt.Fprintf(w, "```\n\n")
	fmt.Fprintf(w, "- **Field 1** `category:slug` — axis-qualified token identifier\n")
	fmt.Fprintf(w, "- **Field 2** label — short human-readable name\n")
	fmt.Fprintf(w, "- **Field 3** heuristics — comma-joined trigger phrases for intent matching\n")
	fmt.Fprintf(w, "- **Field 4** distinctions — pipe-joined `token:note` pairs for cross-reference navigation\n\n")
	fmt.Fprintf(w, "Fields are always present (empty string when no data). This makes the format stable for\n")
	fmt.Fprintf(w, "programmatic consumption: split on tab, index by position.\n\n")
	fmt.Fprintf(w, "**Token discovery rules:**\n\n")
	fmt.Fprintf(w, "- When the input is a natural-language intent phrase, the only permitted discovery call is\n")
	fmt.Fprintf(w, "  `bar lookup`; `bar help tokens --plain | grep` is not a permitted substitute for this case.\n")
	fmt.Fprintf(w, "- When the caller requires the raw four-field tab-separated record (heuristics or distinctions\n")
	fmt.Fprintf(w, "  text verbatim), use `bar help tokens --plain`.\n\n")
	fmt.Fprintf(w, "```bash\n")
	fmt.Fprintf(w, "bar lookup \"root cause\"                  # natural-language intent → use lookup\n")
	fmt.Fprintf(w, "bar lookup \"debug\" --axis method          # restrict to one axis\n")
	fmt.Fprintf(w, "bar lookup \"debug\" --axis method --json   # structured output\n")
	fmt.Fprintf(w, "bar help tokens --plain task              # raw four-field records for all task tokens\n")
	fmt.Fprintf(w, "```\n\n")

	fmt.Fprintf(w, "### Usage Guidance for Automated/Agent Contexts\n\n")
	fmt.Fprintf(w, "- Use `bar build` for all non-interactive prompt generation; it is fully scriptable.\n")
	fmt.Fprintf(w, "- Pass `--no-input` to TUI commands in environments without a TTY to get a fast,\n")
	fmt.Fprintf(w, "  actionable failure rather than a hung process.\n")
	fmt.Fprintf(w, "- Use `--command` to seed the Run Command field when demoing `bar tui2` in\n")
	fmt.Fprintf(w, "  recorded walkthroughs or CI fixture runs.\n")
	fmt.Fprintf(w, "- Use `--fixture` for deterministic snapshot assertions in test suites.\n")
	fmt.Fprintf(w, "- When the input is a natural-language intent phrase, the only permitted discovery call is\n")
	fmt.Fprintf(w, "  `bar lookup \"<intent>\" --axis <axis>`; `bar help tokens --plain | grep` is not a permitted\n")
	fmt.Fprintf(w, "  substitute. Use `--plain` only when the raw four-field tab-separated record is required.\n")
	fmt.Fprintf(w, "- **Avoid shell expansion**: Do not use `$(...)` in bar invocations. Agent harnesses trigger\n")
	fmt.Fprintf(w, "  a permission check for each expanded subcommand. Use `--subject \"text\"` or pipe instead:\n")
	fmt.Fprintf(w, "  `cat file | bar build ...`\n\n")
}

func renderMetadata(w io.Writer, grammar *Grammar, compact bool) {
	if compact {
		// Skip metadata in compact mode
		return
	}
	fmt.Fprintf(w, "## Grammar Metadata\n\n")
	fmt.Fprintf(w, "- **Schema version**: %s\n", grammar.SchemaVersion)
	fmt.Fprintf(w, "- **Total axes**: 7 (completeness, scope, method, form, channel, directional, persona)\n")

	tokenCount := 0
	for _, tokens := range grammar.Axes.Definitions {
		tokenCount += len(tokens)
	}
	fmt.Fprintf(w, "- **Contract axis tokens**: %d\n", tokenCount)
	fmt.Fprintf(w, "- **Tasks**: %d\n", len(grammar.Static.Profiles))
	fmt.Fprintf(w, "- **Persona presets**: %d\n", len(grammar.Persona.Presets))

	fmt.Fprintf(w, "\n---\n\n")
	fmt.Fprintf(w, "## Scope note\n\n")
	fmt.Fprintf(w, "Bar constructs **single-turn structured prompts**. It does not model multi-turn interactive sessions or stateful collaboration loops.\n\n")
	fmt.Fprintf(w, "For iterative work, use the `cocreate` form to structure the response with explicit decision points and iteration-inviting checkpoints. Then continue the conversation manually — bar cannot maintain state across turns.\n\n")
	fmt.Fprintf(w, "Tasks that inherently require statefulness (real-time brainstorming, live negotiation) are outside bar's representational scope. Bar can produce a strong single-turn starting prompt for these interactions.\n\n")
	fmt.Fprintf(w, "---\n\n")
	fmt.Fprintf(w, "*This reference is generated from the current grammar state. Use `bar help llm` to regenerate.*\n")
}

func renderLLMSequencesSection(w io.Writer, grammar *Grammar, compact bool) {
	fmt.Fprintf(w, "## Named Sequences\n\n")
	fmt.Fprintf(w, "Named sequences are directed multi-step workflow patterns. They are a scaffold to consult\n")
	fmt.Fprintf(w, "after generating candidate step structures from token exploration — not the first thing to\n")
	fmt.Fprintf(w, "reach for. Use `bar lookup` and § Token Catalog to find candidate tokens and draft a step\n")
	fmt.Fprintf(w, "structure first; then run `bar sequence list` to see if a named sequence's step structure\n")
	fmt.Fprintf(w, "aligns with what you already generated. A transcript that runs `bar sequence list` before\n")
	fmt.Fprintf(w, "a `bar lookup` Bash tool call result appears in the transcript has not satisfied this ordering.\n")
	fmt.Fprintf(w, "Use `bar sequence show <name>` for steps, mode, and example.\n\n")
	fmt.Fprintf(w, "**Before accepting a named sequence match, answer this gate:** Does this task require parallel exploration of independent areas before its first step can produce useful output? Record your answer as the literal string `Gate: yes` or `Gate: no` before proceeding — a transcript where neither string appears has not answered this gate. If yes, the sequence's first step should be a dispatch step — run `bar help dispatch` to author it and follow the dispatch protocol before proceeding to the sequence's remaining steps. Do not proceed to step 1 of an accepted sequence without a `Gate:` answer. Run `bar sequence show <name>` after the fit justification and wait for its result before step 1. Before executing step 1, write the one line that `bar sequence show` asks for: `Sequence: <name> (<N> steps, mode: <mode>); extra step: <token string or none>`. The mode says how to execute the sequence (e.g. `autonomous` means proceed to each next step without stopping), and the last part names any auxiliary insertion and where it goes. For each phase the task names, write a line in the form `Phase N maps to step: <canonical step name> because <structural reason>` (e.g. `Phase 1 maps to step: artifact production because the task requires producing a new document`) — every phase needs such a line, each with its `because <structural reason>` clause. Each `Phase N maps to step:` line must name a different canonical step. If the count of `Phase N maps to step:` lines in the transcript exceeds the count of canonical steps listed in `bar sequence show <name>` output, the fit is invalid and a custom sequence is required.\n\n")
	fmt.Fprintf(w, "**A sequence defines step roles and order, not the complete token set.** For each step,\n")
	fmt.Fprintf(w, "select at least one additional token (completeness, scope, method, or form) appropriate\n")
	fmt.Fprintf(w, "to that step's role — a `bar build` command containing only the sequence's step token\n")
	fmt.Fprintf(w, "has not satisfied this. Discover candidates from § Token Catalog using the step's role\n")
	fmt.Fprintf(w, "as the intent.\n\n")
	fmt.Fprintf(w, "**Before each step after the first, emit a one-line fit check:** either \"step N role\n")
	fmt.Fprintf(w, "still fits: [reason]\" or \"step N role no longer fits: [reason] — switching to [ad hoc\n")
	fmt.Fprintf(w, "token or stopping]\". A transcript that advances to step N without this line has not\n")
	fmt.Fprintf(w, "performed the check. If fit is lost, switch to an ad hoc chain for remaining steps.\n\n")
	fmt.Fprintf(w, "**When a sequence fits but is missing an auxiliary step:** If all task phases have `Phase N maps to step:` lines and an additional auxiliary step is needed (e.g., a data-gathering step before the first canonical step because required inputs are absent), insert that step at the appropriate position with a one-line justification immediately before the `bar build` call naming why the canonical sequence omits it. Insertion is not abandonment — it is adaptation within the sequence. After executing the inserted step, continue with ALL of the sequence's remaining canonical steps — the inserted step is an addition, not a replacement. A transcript that advances past an information gap without inserting a gathering step, where the task explicitly names information the agent does not have, has not adapted the sequence. **Insertion applies to auxiliary gaps, not to structural mismatches.** A valid insertion is an auxiliary step (e.g., a data-gathering step) that does not correspond to any `Phase N maps to step:` line in the fit justification. If the task names N phases and the sequence has fewer than N canonical steps, the gap is structural — insertion cannot repair it; construct a custom sequence. Do not use insertion to cover phases beyond the canonical steps in `bar sequence show <name>` output: the count of `Phase N maps to step:` lines may not exceed that count.\n\n")
	fmt.Fprintf(w, "**When to prefer a named sequence over an ad hoc chain:**\n")
	fmt.Fprintf(w, "- Any step requires real-world action between LLM steps (experiment, deploy, gather data)\n")
	fmt.Fprintf(w, "- The pattern recurs and ordering is non-obvious\n\n")
	fmt.Fprintf(w, "**When no named sequence fits:** If `bar sequence list` reveals no sequence whose canonical step structure matches your task's phases, construct a custom ad hoc chain — name each step explicitly by role, one `bar build` per step. A transcript that selects a named sequence without a `Phase N maps to step: <name> because <structural reason>` line for each task phase has not satisfied this gate.\n\n")
	fmt.Fprintf(w, "**Execution modes:** `autonomous` (all steps run cold) | `linear` (pause for user input) | `cycle` (repeat until user ends)\n\n")
	fmt.Fprintf(w, "**Dispatch steps:** Any sequence may contain steps of type `dispatch` (shown as `dispatch[fan_out→join]` in `bar sequence show`). A dispatch step fans out to isolated subagents — one per frame — then joins their results before the next step. Dispatch steps are not a sequence mode; they can appear within any execution mode.\n\n")
	fmt.Fprintf(w, "**Action steps:** A step with `type: action` marks an autonomous execution slot — no `bar build`, no subagent. The agent executes the actions named in the prior step's output using available tools (code reads, test runs, API calls, file writes), records the results, then proceeds to the next step. Action steps may have `requires_user_input: true` for interactive sequences where a human must perform the action. `bar sequence show` renders them as `[action]` in the token column with an inline execution note.\n\n")
	fmt.Fprintf(w, "**Dispatch steps with inner sequences:** A dispatch step may carry an `inner` object — an inline mini-sequence that each agent executes. The `inner` object has `mode` (`autonomous`|`cycle`), `stop_when` (prose predicate for cycle termination), and `steps` (the sub-step list). When `inner` is present, each agent runs `bar sequence show` is not needed — the steps are embedded. The agent executes the inner steps according to `inner.mode`, cycling until `inner.stop_when` is met. When `inner` is absent, the agent acts on the prompt_hint alone.\n\n")
	fmt.Fprintf(w, "**Executing a dispatch step** — run `bar help dispatch` to load the live numbered protocol. The output is authoritative — do not improvise from memory or from this section's prose. Reading `bar sequence show` output is not sufficient — `bar sequence show` shows step roles and fan_out/join values but does not contain the numbered execution protocol. Run `bar help dispatch` and read its result before reaching a dispatch step.\n\n")
	fmt.Fprintf(w, "**Authoring a custom dispatch step** — run `bar help dispatch` (no sequence name) to get a blank template showing `fan_out`, `join`, `isolation`, and `inner` placeholders. For a named sequence, run `bar help dispatch <name>` to see the actual values filled in. Declare your values before spawning agents; `fan_out: enumerate` sends one item per agent from the prior output; `fan_out: replicate` sends the full input to every agent with differentiation in each agent's configuration.\n\n")
	fmt.Fprintf(w, "**Embedding inner steps in agent prompts** — run `bar help dispatch <name>` for any sequence with inner steps; the output shows each inner step's token string and bar build gate instructions ready to copy into agent prompts. Every inner step requires its own bar build gate — not just the first step.\n\n")
	fmt.Fprintf(w, "**Step output chaining in inner sequences** — each inner step's output is the `--subject` for the next step's `bar build` call. When authoring agent prompts for a dispatch step with inner steps, the prompt must instruct the agent to pass the prior step's output as `--subject` to the next bar build invocation. A prompt that instructs the agent to run sequential bar build calls without `--subject` chaining produces steps that operate in isolation — each step applies its tokens abstractly rather than to the prior step's concrete output. Call `bar build probe survive ghost audit` with `--subject` set to the output of `bar build make form:prep`, so the steps chain.\n\n")
	fmt.Fprintf(w, "**Parallelization:** When planning multiple sequences, those where neither sequence names the other's output among its inputs may be run as parallel agents — each agent runs its full sequence independently, and results are synthesized afterward. This is a judgment call: parallelize when you can name a specific cost that sequential execution would incur that parallel execution avoids; otherwise run sequentially.\n\n")
	fmt.Fprintf(w, "**When to dispatch for a single task:** Dispatch is not only for executing an already-enumerated list. If a single task has multiple independent dimensions that need to be explored or understood before planning can proceed effectively, run `bar help dispatch` before planning — dispatch discovery agents across those dimensions and synthesize results first. Ask: 'Can I name at least two independent things I would need to investigate before I could write a good plan?' If yes, dispatch. A transcript where `Gate: yes` appears but no `bar help dispatch` Bash tool call result follows has skipped this gate.\n\n")

	if compact {
		fmt.Fprintf(w, "Run `bar sequence list` for available sequences.\n\n")
		return
	}

	names := make([]string, 0, len(grammar.Sequences))
	for k := range grammar.Sequences {
		names = append(names, k)
	}
	sort.Strings(names)

	for _, name := range names {
		seq := grammar.Sequences[name]
		stepSummary := ""
		for i, step := range seq.Steps {
			if i > 0 {
				stepSummary += " → "
			}
			if step.Type == "dispatch" {
				stepSummary += fmt.Sprintf("dispatch[%s→%s]", step.FanOut, step.Join)
			} else {
				stepSummary += step.Role
			}
		}
		fmt.Fprintf(w, "- **%s** (%s): %s\n", name, seq.Mode, seq.Description)
		if seq.Example != "" {
			fmt.Fprintf(w, "  *Example: %s*\n", seq.Example)
		}
		fmt.Fprintf(w, "  Steps: %s\n", stepSummary)
	}
	fmt.Fprintf(w, "\n")
}

// softCapSummary lists the axes that take more than one token, in axis priority order, from the
// grammar's soft-cap table; every other axis takes at most one.
func softCapSummary(grammar *Grammar) string {
	parts := []string{}
	for _, axis := range grammar.Hierarchy.AxisPriority {
		if cap := grammar.AxisSoftCap(axis); cap > 1 {
			parts = append(parts, fmt.Sprintf("%s 0-%d", axis, cap))
		}
	}
	parts = append(parts, "others 0-1")
	return strings.Join(parts, ", ")
}
