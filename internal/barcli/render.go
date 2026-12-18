package barcli

import (
	"fmt"
	"math"
	"sort"
	"strings"
)

const (
	subjectPlaceholder      = "(none provided)"
	sectionReference        = "=== REFERENCE KEY ==="
	sectionAddendum         = "=== ADDENDUM (CLARIFICATION) ==="
	sectionAxes             = "=== AXES 軸 (token types — each governs a different dimension) ==="
	sectionTokens           = "=== TOKENS 役割 ==="
	sectionTokenDefinitions = "=== TOKEN DEFINITIONS 定義 ==="
	sectionCompositionRules = "=== COMPOSITION RULES 合成 (CO-PRESENCE) ===" // ADR-0227
	sectionPersona          = "=== PERSONA (STANCE) ==="
	sectionSubject          = "=== REQUEST ==="
	sectionExecution        = "=== EXECUTION REMINDER ==="
	sectionMeta             = "=== META INTERPRETATION ==="
	sectionFormat           = "=== FORMAT ==="
	sectionLateralSeed      = "=== LATERAL SEED ==="
	sectionMutation         = "=== MUTATION ==="
	sectionPromptlets       = "Promptlets"
)

// writeLeadSections writes the sections that precede definitions: preamble, REQUEST,
// AXES and TOKENS. In embedded mode the TOKENS rows carry no fetch hints.
func writeLeadSections(b *strings.Builder, result *BuildResult) {
	// Preamble: plain user voice constant precedes all sections.
	if p := strings.TrimSpace(result.Preamble); p != "" {
		b.WriteString(p)
		b.WriteString("\n\n")
	}

	// REQUEST: task body + addendum + subject merged into one block.
	taskBody := strings.TrimSpace(result.Task)
	taskBody = strings.TrimPrefix(taskBody, "Task:\n")
	taskBody = strings.TrimPrefix(taskBody, "Task:")
	taskBody = strings.TrimSpace(taskBody)

	// Each present part is prefixed with its label from the grammar
	// (metaPromptConfig.REQUEST_LABELS), so the preamble's T ∘ A (S) relation
	// can be read off the block.
	labeled := func(key, text string) string {
		if label := strings.TrimSpace(result.RequestLabels[key]); label != "" {
			return label + " " + text
		}
		return text
	}
	var requestParts []string
	if taskBody != "" {
		requestParts = append(requestParts, labeled("task", taskBody))
	}
	if strings.TrimSpace(result.Addendum) != "" {
		requestParts = append(requestParts, labeled("addendum", strings.TrimSpace(result.Addendum)))
	}
	subject := strings.TrimSpace(result.Subject)
	if subject != "" {
		requestParts = append(requestParts, labeled("subject", subject))
	}
	requestBody := strings.Join(requestParts, "\n\n")
	if requestBody == "" {
		requestBody = subjectPlaceholder
	}
	writeSection(b, sectionSubject, requestBody)

	// AXES: one bullet per active axis with its role description.
	b.WriteString(sectionAxes)
	b.WriteString("\n")
	if len(result.HydratedConstraints) == 0 {
		b.WriteString("(none)\n\n")
	} else {
		seenAxes := make(map[string]struct{})
		for _, constraint := range result.HydratedConstraints {
			axisKey := strings.ToLower(strings.TrimSpace(constraint.Axis))
			if _, seen := seenAxes[axisKey]; seen {
				continue
			}
			seenAxes[axisKey] = struct{}{}
			desc := ""
			if result.AxisDescriptions != nil {
				desc = result.AxisDescriptions[axisKey]
			}
			if desc != "" {
				fmt.Fprintf(b, "- %s: %s\n", axisKey, desc)
			} else {
				fmt.Fprintf(b, "- %s\n", axisKey)
			}
		}
		if ai := strings.TrimSpace(result.AxisInteraction); ai != "" {
			fmt.Fprintf(b, "%s\n", ai)
		}
		if ji := strings.TrimSpace(result.JoinInteraction); ji != "" {
			fmt.Fprintf(b, "%s\n", ji)
		}
		b.WriteString("\n")
	}

	// TOKENS: one bullet per active axis including persona row.
	// Definitions are omitted; load any unfamiliar token with: bar help token <name>
	b.WriteString(sectionTokens)
	b.WriteString("\n")
	if len(result.HydratedConstraints) == 0 && result.Persona == (PersonaResult{}) {
		b.WriteString("(none)\n\n")
	} else {
		if !result.EmbedDefinitions {
			b.WriteString(strings.TrimSpace(result.TokenLoading) + "\n")
		} else if strings.TrimSpace(result.EmbedLoading) != "" {
			b.WriteString(strings.TrimSpace(result.EmbedLoading) + "\n")
		}
		for _, constraint := range result.HydratedConstraints {
			axisKey := strings.ToLower(strings.TrimSpace(constraint.Axis))
			token := strings.TrimSpace(constraint.Token)
			kanji := strings.TrimSpace(constraint.Kanji)
			writeTokenLine(b, axisKey, token, kanji, result.EmbedDefinitions)
			// Embedded mode carries the conflict note with the definition below.
			if !result.EmbedDefinitions && constraint.ConflictNote != "" {
				fmt.Fprintf(b, "  ↳ %s\n", constraint.ConflictNote)
			}
		}
		personaWritten := false
		for _, p := range result.HydratedPersona {
			axisKey := strings.ToLower(strings.TrimSpace(p.Axis))
			if axisKey == "persona_preset" {
				continue
			}
			tok := strings.TrimSpace(p.Token)
			pKanji := strings.TrimSpace(p.Kanji)
			if tok != "" {
				writeTokenLine(b, axisKey, tok, pKanji, result.EmbedDefinitions)
				personaWritten = true
			}
		}
		if !personaWritten {
			b.WriteString("- persona = (none)\n")
		}
		b.WriteString("\n")
	}

}

// writeTailSections writes FORMAT, META, and the opt-in seed and mutation sections.
func writeTailSections(b *strings.Builder, result *BuildResult) {
	writeSection(b, sectionFormat, result.PlanningDirective)
	writeSection(b, sectionMeta, result.MetaInterpretationGuidance)

	// LATERAL SEED: opt-in creative seed injected via --seed-words. Emitted only
	// when words are present, so a build without the flag is byte-identical to before.
	if len(result.LateralSeed) > 0 {
		writeSection(b, sectionLateralSeed, lateralSeedBody(result.LateralSeedBodySingular, result.LateralSeedBodyPlural, result.LateralSeed))
	}

	// MUTATION: opt-in stance perturbation injected via --mutate. Emitted only
	// when a locus is present, so a build without the flag is byte-identical to before.
	if result.Mutation != "" {
		writeSection(b, sectionMutation, mutationBody(result.MutationInstruction, result.Mutation))
	}

}

// RenderPlainText builds the human-readable output for the CLI. In embedded mode it
// returns the whole embedded output as a single page.
func RenderPlainText(result *BuildResult) string {
	if result.EmbedDefinitions {
		return paginateEmbedded(result, math.MaxInt32, nil)[0]
	}
	var b strings.Builder
	writeLeadSections(&b, result)

	// ADR-0227: inject COMPOSITION RULES section when token co-presence activates compositions with non-empty prose.
	var nonEmptyCompositions []Composition
	for _, comp := range result.ActiveCompositions {
		if strings.TrimSpace(comp.Prose) != "" {
			nonEmptyCompositions = append(nonEmptyCompositions, comp)
		}
	}
	if len(nonEmptyCompositions) > 0 {
		b.WriteString(sectionCompositionRules)
		b.WriteString("\n")
		b.WriteString("↓ [Additional rules that apply because specific token combinations are co-present. Applied on top of TOKENS.]\n")
		b.WriteString(strings.TrimSpace(result.CompositionLoading) + "\n")
		for _, comp := range nonEmptyCompositions {
			name := strings.TrimSpace(comp.Name)
			fmt.Fprintf(&b, "- %s  → bar help composition %s\n", name, name)
		}
		b.WriteString("\n")
	}

	writeTailSections(&b, result)

	return strings.TrimRight(b.String(), "\n") + "\n"
}

// writeTokenLine emits one "- <axis> = <token> [kanji]" row of the TOKENS section.
// Outside embedded mode the row ends with the fetch hint "→ bar help token <slug>".
func writeTokenLine(b *strings.Builder, axisKey, token, kanji string, embed bool) {
	label := token
	if kanji != "" {
		label = token + " " + kanji
	}
	if embed {
		fmt.Fprintf(b, "- %s = %s\n", axisKey, label)
		return
	}
	slug := strings.ReplaceAll(strings.ToLower(token), " ", "-")
	// A joined token (a+b) has no help entry of its own; point at each part.
	slug = strings.ReplaceAll(slug, "+", " ")
	fmt.Fprintf(b, "- %s = %s  → bar help token %s\n", axisKey, label, slug)
}

// writeEmbeddedDefinitions emits the TOKEN DEFINITIONS section used by --embed:
// one "- <axis> (<token> [kanji]): <description>" row per active token, with any
// conflict note beneath it, then the persona rows.
func writeEmbeddedDefinitions(b *strings.Builder, result *BuildResult) {
	b.WriteString(sectionTokenDefinitions)
	b.WriteString("\n")
	for _, constraint := range result.HydratedConstraints {
		axisKey := strings.ToLower(strings.TrimSpace(constraint.Axis))
		token := strings.TrimSpace(constraint.Token)
		desc := strings.TrimSpace(constraint.Description)
		if token == "" {
			continue
		}
		fmt.Fprintf(b, "- %s (%s): %s\n", axisKey, token, desc)
		if constraint.ConflictNote != "" {
			fmt.Fprintf(b, "  ↳ %s\n", constraint.ConflictNote)
		}
	}
	if len(result.HydratedPersona) > 0 {
		writePersonaDefinitionRow(b, result.HydratedPersona)
	}
	b.WriteString("\n")
}

// mutationBody renders the mutation instruction by substituting the locus token
// name into the grammar-sourced template (SSOT: MUTATION_INSTRUCTION in
// lib/metaPromptConfig.py). Every "{locus}" placeholder is replaced. Mirrored by
// mutationBody() in web/src/lib/renderPrompt.ts, which reads the same field.
func mutationBody(template, locus string) string {
	return strings.ReplaceAll(template, "{locus}", locus)
}

// lateralSeedBody renders the seed words by substituting the comma-joined quoted
// word list into the grammar-sourced template (SSOT: LATERAL_SEED_BODY_SINGULAR /
// LATERAL_SEED_BODY_PLURAL in lib/metaPromptConfig.py). Singular framing is used
// for one word, plural for several. Every "{words}" placeholder is replaced.
// Mirrored by lateralSeedBody() in web/src/lib/renderPrompt.ts.
func lateralSeedBody(singular, plural string, words []string) string {
	quoted := make([]string, len(words))
	for i, w := range words {
		quoted[i] = fmt.Sprintf("%q", w)
	}
	joined := strings.Join(quoted, ", ")
	template := plural
	if len(words) == 1 {
		template = singular
	}
	return strings.ReplaceAll(template, "{words}", joined)
}

// buildPersonaTokenSummary returns a short token summary string for the TOKENS row,
// or empty string when no persona axes are active.
func buildPersonaTokenSummary(p PersonaResult) string {
	var parts []string
	if p.Preset != "" {
		parts = append(parts, p.Preset)
	} else {
		if p.Voice != "" {
			parts = append(parts, p.Voice)
		}
		if p.Audience != "" {
			parts = append(parts, p.Audience)
		}
		if p.Tone != "" {
			parts = append(parts, p.Tone)
		}
		if p.Intent != "" {
			parts = append(parts, p.Intent)
		}
	}
	return strings.Join(parts, ", ")
}

// writePersonaDefinitionRow emits one "- <axis> (<token>): <desc>" line per persona axis
// into TOKEN DEFINITIONS, matching the format of constraint token lines.
func writePersonaDefinitionRow(b *strings.Builder, promptlets []HydratedPromptlet) {
	written := false
	for _, p := range promptlets {
		axisKey := strings.ToLower(strings.TrimSpace(p.Axis))
		if axisKey == "persona_preset" {
			continue
		}
		tok := strings.TrimSpace(p.Token)
		kanji := strings.TrimSpace(p.Kanji)
		desc := strings.TrimSpace(p.Description)
		if tok == "" {
			continue
		}
		tokenWithKanji := tok
		if kanji != "" {
			tokenWithKanji = fmt.Sprintf("%s %s", tok, kanji)
		}
		if desc != "" {
			fmt.Fprintf(b, "- %s (%s): %s\n", axisKey, tokenWithKanji, desc)
		} else {
			fmt.Fprintf(b, "- %s (%s)\n", axisKey, tokenWithKanji)
		}
		written = true
	}
	if !written {
		b.WriteString("- persona (none): No communication-identity styling applied.\n")
	}
}

func writeSection(b *strings.Builder, heading string, body string) {
	b.WriteString(heading)
	b.WriteString("\n")
	if strings.TrimSpace(body) == "" {
		b.WriteString("(none)\n\n")
		return
	}
	b.WriteString(body)
	b.WriteString("\n\n")
}

// writeSectionWithContract writes a section header, an optional inline contract
// line sourced from the grammar's ReferenceKeyContracts (ADR-0176), then the body.
func writeSectionWithContract(b *strings.Builder, heading string, contract string, body string) {
	b.WriteString(heading)
	b.WriteString("\n")
	if c := strings.TrimSpace(contract); c != "" {
		fmt.Fprintf(b, "↓ [%s]\n", c)
	}
	if strings.TrimSpace(body) == "" {
		b.WriteString("(none)\n\n")
		return
	}
	b.WriteString(body)
	b.WriteString("\n\n")
}

func writePersonaSection(b *strings.Builder, persona PersonaResult, promptlets []HydratedPromptlet, contract string) bool {
	axisEntries := make(map[string][]HydratedPromptlet)
	hasPromptletData := false
	for _, entry := range promptlets {
		axisKey := strings.ToLower(strings.TrimSpace(entry.Axis))
		if axisKey == "" || axisKey == "persona_preset" {
			continue
		}
		axisEntries[axisKey] = append(axisEntries[axisKey], entry)
		if strings.TrimSpace(entry.Token) != "" || strings.TrimSpace(entry.Description) != "" {
			hasPromptletData = true
		}
	}

	hasPersona := persona != (PersonaResult{})
	if !hasPersona && !hasPromptletData {
		return false
	}

	b.WriteString(sectionPersona)
	b.WriteString("\n")
	if c := strings.TrimSpace(contract); c != "" {
		fmt.Fprintf(b, "↓ [%s]\n", c)
	}

	if persona.Preset != "" {
		label := persona.Preset
		if persona.PresetLabel != "" && persona.PresetLabel != persona.Preset {
			label = fmt.Sprintf("%s — %s", persona.Preset, persona.PresetLabel)
		}
		fmt.Fprintf(b, "- Preset: %s\n", label)
	}

	type axisDisplay struct {
		key   string
		label string
		value string
	}

	axisOrder := []axisDisplay{
		{key: "voice", label: "Voice", value: persona.Voice},
		{key: "audience", label: "Audience", value: persona.Audience},
		{key: "tone", label: "Tone", value: persona.Tone},
		{key: "intent", label: "Intent", value: persona.Intent},
	}

	for _, axis := range axisOrder {
		token := strings.TrimSpace(axis.value)
		desc := ""
		kanji := ""
		entries := axisEntries[axis.key]
		tokens := make([]string, 0, len(entries))
		for _, entry := range entries {
			if t := strings.TrimSpace(entry.Token); t != "" {
				tokens = append(tokens, t)
			}
			if desc == "" && strings.TrimSpace(entry.Description) != "" {
				desc = strings.TrimSpace(entry.Description)
			}
			if kanji == "" && strings.TrimSpace(entry.Kanji) != "" {
				kanji = strings.TrimSpace(entry.Kanji)
			}
		}
		if token == "" && len(tokens) > 0 {
			deduped := dedupeInOrder(tokens)
			token = strings.Join(deduped, ", ")
		}

		if token == "" && desc == "" {
			delete(axisEntries, axis.key)
			continue
		}

		tokenWithKanji := token
		if kanji != "" {
			tokenWithKanji = fmt.Sprintf("%s %s", token, kanji)
		}

		if token == "" {
			fmt.Fprintf(b, "- %s — %s\n", axis.label, desc)
		} else if desc == "" {
			fmt.Fprintf(b, "- %s (%s)\n", axis.label, tokenWithKanji)
		} else {
			fmt.Fprintf(b, "- %s (%s): %s\n", axis.label, tokenWithKanji, desc)
		}

		delete(axisEntries, axis.key)
	}

	noteLines := make([]string, 0)
	if len(axisEntries) > 0 {
		keys := make([]string, 0, len(axisEntries))
		for key := range axisEntries {
			keys = append(keys, key)
		}
		sort.Strings(keys)
		for _, key := range keys {
			entries := axisEntries[key]
			for _, entry := range entries {
				formatted := strings.TrimSpace(renderPromptlet(entry))
				if formatted == "" {
					continue
				}
				noteLines = append(noteLines, formatted)
			}
		}
	}

	if len(noteLines) > 0 {
		fmt.Fprintf(b, "- Additional stance notes:\n")
		for _, line := range noteLines {
			fmt.Fprintf(b, "  • %s\n", line)
		}
	}

	return true
}
