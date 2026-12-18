package barcli

import (
	"errors"
	"fmt"
	"os"
	"sort"
	"strings"

	"github.com/jaresty/talon-ai-tools/internal/barcli/tokens"
)

const (
	errorUnknownToken   = "unknown_token"
	errorConflict       = "conflict"
	errorPresetConflict = "preset_conflict"
	errorFormat         = "format"
	errorMissingStatic  = "missing_static"
)

// BuildResult captures the structured output of `bar build`.
type BuildResult struct {
	TokenLoading        string              `json:"-"`
	EmbedLoading        string              `json:"-"` // loading instruction for multi-page embedded output
	EmbedPageCount      int                 `json:"-"` // page count, set on page 1 of a multi-page embedded build
	EmbedPending        []string            `json:"-"` // what later pages hold, as "<label> (page N)"
	CompositionLoading  string              `json:"-"`
	SchemaVersion       string              `json:"schema_version"`
	ReferenceKey               ReferenceKeyContracts `json:"reference_key,omitempty"`
	Preamble                   string              `json:"preamble,omitempty"`
	RequestLabels              map[string]string   `json:"request_labels,omitempty"`
	AxisInteraction            string              `json:"axis_interaction,omitempty"`
	JoinInteraction            string              `json:"join_interaction,omitempty"`
	PlanningDirective          string              `json:"planning_directive,omitempty"`
	MetaInterpretationGuidance string              `json:"meta_interpretation_guidance,omitempty"`
	MutationInstruction        string              `json:"mutation_instruction,omitempty"`         // --mutate template ({locus} placeholder)
	LateralSeedBodySingular    string              `json:"lateral_seed_body_singular,omitempty"`   // --seed-words template, one word ({words})
	LateralSeedBodyPlural      string              `json:"lateral_seed_body_plural,omitempty"`     // --seed-words template, many words ({words})
	SubjectFraming             string              `json:"subject_framing,omitempty"`
	Subject             string              `json:"subject"`
	Addendum            string              `json:"addendum,omitempty"`
	Task                string              `json:"task"`
	Constraints         []string            `json:"constraints"`
	HydratedConstraints []HydratedPromptlet `json:"hydrated_constraints"`
	AxisDescriptions    map[string]string   `json:"axis_descriptions,omitempty"`
	Axes                AxesResult          `json:"axes"`
	Persona             PersonaResult       `json:"persona,omitempty"`
	HydratedPersona     []HydratedPromptlet `json:"hydrated_persona,omitempty"`
	Tokens              []string            `json:"tokens,omitempty"`
	ActiveCompositions  []Composition       `json:"active_compositions,omitempty"` // ADR-0227
	LateralSeed         []string            `json:"lateral_seed,omitempty"`        // curated random nouns injected via --seed-words
	Mutation            string              `json:"mutation,omitempty"`            // locus token perturbed via --mutate
	EmbedDefinitions    bool                `json:"-"`                            // --embed: inline definitions and composition prose in PlainText
	PlainText           string              `json:"-"`
}

type AxesResult struct {
	Static       string   `json:"task"`
	Completeness string   `json:"completeness,omitempty"`
	Scope        []string `json:"scope,omitempty"`
	Method       []string `json:"method,omitempty"`
	Form         []string `json:"form,omitempty"`
	Channel      []string `json:"channel,omitempty"`
	Directional  string   `json:"directional,omitempty"`
}

type PersonaResult struct {
	Preset      string `json:"preset,omitempty"`
	PresetLabel string `json:"preset_label,omitempty"`
	Voice       string `json:"voice,omitempty"`
	Audience    string `json:"audience,omitempty"`
	Tone        string `json:"tone,omitempty"`
	Intent      string `json:"intent,omitempty"`
}

type HydratedPromptlet struct {
	Axis         string `json:"axis"`
	Token        string `json:"token"`
	Description  string `json:"description"`
	Kanji        string `json:"kanji,omitempty"`
	Category     string `json:"category,omitempty"`     // ADR-0144: semantic family category (method axis only)
	ConflictNote string `json:"conflict_note,omitempty"` // ADR-0153: render-time constraint conflict note
}

type buildState struct {
	grammar *Grammar

	static         string
	staticExplicit bool

	topology string

	completeness         string
	completenessExplicit bool

	scope       []string
	method      []string
	form        []string
	channel     []string
	directional string

	// joined maps a "+"-joined token (e.g. "fail+time") to its canonical parts in order.
	joined map[string][]string

	personaPreset      string
	personaPresetLabel string
	personaVoice       string
	personaAudience    string
	personaTone        string
	personaIntent      string

	overrideMode bool

	recognized          map[string][]string
	unrecognized        []string
	pendingUnknownErrs  []*CLIError
	hydratedConstraints []HydratedPromptlet
	hydratedPersona     []HydratedPromptlet
}

func newBuildState(g *Grammar) *buildState {
	static := g.Hierarchy.Defaults.Task
	// Per ADR 0086: "infer" was retired. Default to empty string to allow open-ended
	// responses when no task is specified.
	completeness := g.Hierarchy.Defaults.Completeness
	return &buildState{
		grammar:      g,
		static:       static,
		completeness: completeness,
		scope:        []string{},
		method:       []string{},
		form:         []string{},
		channel:      []string{},
		recognized:   make(map[string][]string),
		joined:       make(map[string][]string),
	}
}

func (s *buildState) requireSlugInput(canonical, source string) *CLIError {
	if s == nil || s.grammar == nil {
		return nil
	}
	canonical = strings.TrimSpace(canonical)
	source = strings.TrimSpace(source)
	if canonical == "" || source == "" {
		return nil
	}
	if idx := strings.Index(canonical, "="); idx >= 0 {
		value := strings.TrimSpace(canonical[idx+1:])
		if value == "" {
			return nil
		}
	}
	slug := s.grammar.slugForToken(canonical)
	normalizedSlug := strings.ToLower(strings.TrimSpace(slug))
	normalizedSource := strings.ToLower(source)
	canonicalNormalized := strings.ToLower(canonical)

	if strings.Contains(canonical, "=") {
		if normalizedSource == canonicalNormalized {
			return nil
		}
	}

	if normalizedSource == normalizedSlug && normalizedSlug != "" {
		return nil
	}
	if canonicalNormalized == normalizedSlug && normalizedSlug != "" {
		return nil
	}
	if normalizedSource == canonicalNormalized {
		s.unrecognized = append(s.unrecognized, source)
		reason := slug
		if reason == "" {
			reason = canonical
		}
		return s.fail(&CLIError{
			Type:         errorUnknownToken,
			Message:      fmt.Sprintf("token %q must use slug %q", source, reason),
			Unrecognized: append([]string{}, s.unrecognized...),
			Recognized:   s.cloneRecognized(),
		})
	}
	return nil
}

// Build assembles the canonical prompt recipe from the supplied tokens.
func Build(g *Grammar, tokens []string) (*BuildResult, *CLIError) {
	var normalizedTokens []NormalizedToken
	if os.Getenv("BAR_DISABLE_MULTIWORD") != "1" {
		normalizedTokens = g.NormalizeTokensWithSource(tokens)
	} else {
		normalizedTokens = make([]NormalizedToken, 0, len(tokens))
		for _, raw := range tokens {
			trimmed := strings.TrimSpace(raw)
			if trimmed == "" {
				continue
			}
			normalizedTokens = append(normalizedTokens, NormalizedToken{
				Canonical: trimmed,
				Source:    trimmed,
			})
		}
	}
	state := newBuildState(g)

	filtered := make([]NormalizedToken, 0, len(normalizedTokens))
	for _, entry := range normalizedTokens {
		if _, ok := parseSkipStage(entry.Canonical); ok {
			continue
		}
		filtered = append(filtered, entry)
	}
	normalizedTokens = filtered

	for _, entry := range normalizedTokens {
		token := strings.TrimSpace(entry.Canonical)
		if token == "" {
			continue
		}

		if !state.overrideMode {

			if strings.HasPrefix(token, "persona=") {
				preset := strings.TrimSpace(strings.TrimPrefix(token, "persona="))
				if preset == "" {
					return nil, state.errorf(errorFormat, "persona preset requires a value")
				}

				if err := state.applyPersonaPreset(preset, false); err != nil {
					return nil, err
				}
				continue
			}
			if strings.Contains(token, "=") {
				state.overrideMode = true
			} else {
				if err := state.applyShorthandToken(token); err != nil {
					return nil, err
				}
				continue
			}
		}

		if err := state.applyOverrideToken(token); err != nil {
			return nil, err
		}
	}

	if len(state.pendingUnknownErrs) > 0 {
		return nil, formatCombinedUnrecognizedError(state.pendingUnknownErrs, state.cloneRecognized())
	}

	if err := state.finalise(); err != nil {
		return nil, err
	}

	return state.toResult(), nil
}

var knownAxes = map[string]bool{
	"task": true, "topology": true, "completeness": true, "scope": true,
	"method": true, "form": true, "channel": true, "directional": true,
}

var knownPersonaAxes = map[string]bool{
	"voice": true, "audience": true, "tone": true, "intent": true,
}

func (s *buildState) applyShorthandToken(token string) *CLIError {
	var axisHint string
	var personaAxisHint string
	if idx := strings.Index(token, ":"); idx > 0 {
		prefix, suffix := token[:idx], token[idx+1:]
		if knownAxes[prefix] {
			axisHint = prefix
			token = suffix
		} else if knownPersonaAxes[prefix] {
			personaAxisHint = prefix
			token = suffix
		}
	}
	if axisHint == "" {
		if s.isTask(token) {
			if s.staticExplicit {
				return s.errorf(errorConflict, "multiple task tokens provided")
			}
			s.static = token
			s.staticExplicit = true
			s.addRecognized("task", token)
			return nil
		}
	}

	if axisHint != "" {
		if axisHint == "task" {
			if s.isTask(token) {
				if s.staticExplicit {
					return s.errorf(errorConflict, "multiple task tokens provided")
				}
				s.static = token
				s.staticExplicit = true
				s.addRecognized("task", token)
				return nil
			}
			return s.unknownValue(axisHint, token)
		}
		if canonical := s.canonicalAxisToken(axisHint, token); canonical != "" {
			return s.applyShorthandAxis(axisHint, canonical)
		}
		return s.unknownValue(axisHint, token)
	}

	if personaAxisHint != "" {
		canonical := s.canonicalPersonaToken(personaAxisHint, token)
		if canonical == "" {
			return s.unknownValue(personaAxisHint, token)
		}
		return s.applyPersonaAxis(personaAxisHint, canonical, false)
	}

	if axis, canonical, ok := s.resolveAxisToken(token); ok {
		return s.applyShorthandAxis(axis, canonical)
	}

	if axis, ok := s.resolvePersonaToken(token); ok {
		return s.applyPersonaAxis(axis, token, false)
	}

	// Check if token is a persona preset (no persona= prefix required)
	if _, _, ok := s.grammar.ResolvePersonaPreset(token); ok {
		return s.applyPersonaPreset(token, false)
	}

	if strings.Contains(token, "+") {
		return s.applyJoinedToken(token)
	}

	return s.unknownValue("", token)
}

// applyJoinedToken resolves a "+"-joined token (a+b, a+b+c) whose parts all belong to
// one multi-token axis (scope or method) and records it as a single token.
func (s *buildState) applyJoinedToken(token string) *CLIError {
	var axis string
	rawParts := strings.Split(token, "+")
	parts := make([]string, 0, len(rawParts))
	for _, raw := range rawParts {
		partAxis, canonical, ok := s.resolveAxisToken(raw)
		if !ok {
			return s.errorf(errorUnknownToken, "joined token %q: unrecognized part %q", token, raw)
		}
		if axis == "" {
			axis = partAxis
		}
		if partAxis != axis {
			return s.errorf(errorConflict, "joined token %q: parts must share one axis (%q is %s, not %s)", token, raw, partAxis, axis)
		}
		parts = append(parts, canonical)
	}
	if axis != "scope" && axis != "method" {
		return s.errorf(errorConflict, "joined token %q: only scope and method tokens can be joined, not %s", token, axis)
	}
	joined := strings.Join(parts, "+")
	s.joined[joined] = parts
	return s.applyShorthandAxis(axis, joined)
}

func (s *buildState) applyOverrideToken(token string) *CLIError {
	ctx := tokens.OverrideContext{
		IsTask:        s.isTask,
		IsAxisToken:   s.isAxisToken,
		AxisCap:       s.axisCap,
		SplitList:     s.splitValueList,
		Contains:      contains,
		AddRecognized: s.addRecognized,
		Errorf: func(kind, format string, args ...any) error {
			return s.errorf(kind, format, args...)
		},
		UnknownValue: func(axis, value string) error {
			return s.unknownValue(axis, value)
		},
		ApplyPersona: func(axis, value string, override bool) error {
			return s.applyPersonaAxis(axis, value, override)
		},
		SetTask: func(value string) error {
			s.static = value
			s.staticExplicit = true
			return nil
		},
		SetTopology: func(value string) error {
			if s.topology != "" {
				return s.errorf(errorConflict, "topology accepts a single token")
			}
			s.topology = value
			return nil
		},
		SetCompleteness: func(value string) error {
			s.completeness = value
			s.completenessExplicit = true
			return nil
		},
		SetScope: func(values []string) error {
			s.scope = append([]string(nil), values...)
			return nil
		},
		SetMethod: func(values []string) error {
			s.method = append([]string(nil), values...)
			return nil
		},
		SetForm: func(value string) error {
			s.form = []string{value}
			return nil
		},
		SetChannel: func(value string) error {
			if contains(s.channel, value) {
				return nil
			}
			if cap := s.axisCap("channel"); cap > 0 && len(s.channel) >= cap {
				return s.errorf(errorConflict, "channel supports at most %d tokens", cap)
			}
			s.channel = append(s.channel, value)
			return nil
		},
		SetDirectional: func(value string) error {
			s.directional = value
			return nil
		},
	}

	if err := tokens.ApplyOverride(ctx, token); err != nil {
		var cliErr *CLIError
		if errors.As(err, &cliErr) {
			return cliErr
		}
		return s.errorf(errorFormat, "%s", err.Error())
	}
	return nil
}

func (s *buildState) applyShorthandAxis(axis, token string) *CLIError {
	switch axis {
	case "topology":
		if s.topology != "" {
			return s.errorf(errorConflict, "topology accepts a single token")
		}
		s.topology = token
	case "completeness":
		if s.completenessExplicit {
			return s.errorf(errorConflict, "multiple completeness tokens provided")
		}
		s.completeness = token
		s.completenessExplicit = true
	case "scope":
		if contains(s.scope, token) {
			return nil
		}
		cap := s.axisCap(axis)
		if cap > 0 && len(s.scope) >= cap {
			return s.errorf(errorConflict, "scope supports at most %d tokens", cap)
		}
		s.scope = append(s.scope, token)
	case "method":
		if contains(s.method, token) {
			return nil
		}
		cap := s.axisCap(axis)
		if cap > 0 && len(s.method) >= cap {
			return s.errorf(errorConflict, "method supports at most %d tokens", cap)
		}
		s.method = append(s.method, token)
	case "form":
		if len(s.form) > 0 {
			return s.errorf(errorConflict, "form accepts a single token")
		}
		s.form = append(s.form, token)
	case "channel":
		if contains(s.channel, token) {
			return nil
		}
		cap := s.axisCap(axis)
		if cap > 0 && len(s.channel) >= cap {
			return s.errorf(errorConflict, "channel supports at most %d tokens", cap)
		}
		s.channel = append(s.channel, token)
	case "directional":
		if s.directional != "" {
			return s.errorf(errorConflict, "directional accepts a single token")
		}
		s.directional = token
	default:
		return s.unknownValue(axis, token)
	}

	s.addRecognized(axis, token)
	return nil
}

func (s *buildState) applyPersonaPreset(value string, override bool) *CLIError {
	if override {
		return s.errorf(errorPresetConflict, "persona presets must appear before overrides")
	}
	if s.personaPreset != "" {
		return s.errorf(errorPresetConflict, "multiple persona presets supplied")
	}
	key, preset, ok := s.grammar.ResolvePersonaPreset(value)
	if !ok {
		return s.unknownValue("persona", value)
	}
	s.personaPreset = key
	s.personaPresetLabel = strings.TrimSpace(preset.Label)
	if preset.Voice != nil {
		v := strings.TrimSpace(*preset.Voice)
		if v != "" {
			s.personaVoice = v
			s.addRecognized("voice", v)
		}
	}
	if preset.Audience != nil {
		a := strings.TrimSpace(*preset.Audience)
		if a != "" {
			s.personaAudience = a
			s.addRecognized("audience", a)
		}
	}
	if preset.Tone != nil {
		t := strings.TrimSpace(*preset.Tone)
		if t != "" {
			s.personaTone = t
			s.addRecognized("tone", t)
		}
	}
	s.addRecognized("persona_preset", key)
	return nil
}

func (s *buildState) applyPersonaAxis(axis, token string, override bool) *CLIError {
	// Resolve slug form (e.g. "to-product-manager") to canonical form
	// (e.g. "to product manager") so both forms are accepted consistently.
	if canonical := s.canonicalPersonaToken(axis, token); canonical != "" {
		token = canonical
	} else if axis != "intent" {
		return s.unknownValue(axis, token)
	}
	if axis == "intent" && !s.isPersonaToken(axis, token) {
		return s.unknownValue(axis, token)
	}

	switch axis {
	case "voice":
		if s.personaVoice != "" && !override {
			return s.errorf(errorConflict, "voice provided multiple times in shorthand")
		}
		s.personaVoice = token
	case "audience":
		if s.personaAudience != "" && !override {
			return s.errorf(errorConflict, "audience provided multiple times in shorthand")
		}
		s.personaAudience = token
	case "tone":
		if s.personaTone != "" && !override {
			return s.errorf(errorConflict, "tone provided multiple times in shorthand")
		}
		s.personaTone = token
	case "intent":
		if s.personaIntent != "" && !override {
			return s.errorf(errorConflict, "intent provided multiple times in shorthand")
		}
		s.personaIntent = token
	default:
		return s.unknownValue(axis, token)
	}
	s.addRecognized(axis, token)
	return nil
}

func (s *buildState) resolveAxisToken(token string) (axis string, canonical string, ok bool) {
	for _, a := range s.grammar.Hierarchy.AxisPriority {
		if c := s.canonicalAxisToken(a, token); c != "" {
			return a, c, true
		}
	}
	for a := range s.grammar.axisTokens {
		if c := s.canonicalAxisToken(a, token); c != "" {
			return a, c, true
		}
	}
	return "", "", false
}

func (s *buildState) resolvePersonaToken(token string) (string, bool) {
	for axis := range s.grammar.personaTokens {
		if s.isPersonaToken(axis, token) {
			return axis, true
		}
	}
	return "", false
}

func (s *buildState) isAxisToken(axis, token string) bool {
	return s.canonicalAxisToken(axis, token) != ""
}

func (s *buildState) canonicalAxisToken(axis, token string) string {
	if axis == "" {
		return ""
	}
	set := s.grammar.axisTokens[axis]
	if set == nil {
		return ""
	}
	if _, ok := set[token]; ok {
		return token
	}
	lower := strings.ToLower(token)
	if _, ok := set[lower]; ok {
		return lower
	}
	deslug := strings.ReplaceAll(lower, "-", " ")
	if deslug != lower {
		if _, ok := set[deslug]; ok {
			return deslug
		}
	}
	return ""
}

func (s *buildState) isPersonaToken(axis, token string) bool {
	return s.canonicalPersonaToken(axis, token) != ""
}

// canonicalPersonaToken returns the canonical form of a persona token for the
// given axis, or "" if not found. Accepts exact match, lowercase match, or
// slug form (dashes converted to spaces, e.g. "to-product-manager" → "to product manager").
func (s *buildState) canonicalPersonaToken(axis, token string) string {
	set := s.grammar.personaTokens[axis]
	if set == nil {
		return ""
	}
	if _, ok := set[token]; ok {
		return token
	}
	lower := strings.ToLower(token)
	if _, ok := set[lower]; ok {
		return lower
	}
	// Use the grammar's slug-to-canonical map to resolve proper-noun tokens like
	// "to CEO" or "to Kent Beck" whose canonical forms preserve uppercase letters.
	// slugToCanonical["to-ceo"] = "to CEO" is populated by initialiseSlugs.
	if canonical, ok := s.grammar.slugToCanonical[lower]; ok {
		if _, ok := set[canonical]; ok {
			return canonical
		}
	}
	// De-slugify: replace dashes with spaces to match canonical multi-word tokens.
	deslug := strings.ReplaceAll(lower, "-", " ")
	if deslug != lower {
		if _, ok := set[deslug]; ok {
			return deslug
		}
	}
	return ""
}

func (s *buildState) axisCap(axis string) int {
	if cap, ok := s.grammar.Hierarchy.AxisSoftCaps[axis]; ok {
		return cap
	}
	return 0
}

func (s *buildState) isTask(token string) bool {
	if token == "" {
		return false
	}
	if _, ok := s.grammar.Static.Profiles[token]; ok {
		return true
	}
	if _, ok := s.grammar.Static.Descriptions[token]; ok {
		return true
	}
	return false
}

func (s *buildState) splitValueList(value string) []string {
	collect := func(segment string) []string {
		words := strings.Fields(segment)
		return s.grammar.NormalizeTokens(words)
	}

	if strings.Contains(value, ",") {
		parts := strings.Split(value, ",")
		out := make([]string, 0, len(parts))
		for _, part := range parts {
			p := strings.TrimSpace(part)
			if p == "" {
				continue
			}
			out = append(out, collect(p)...)
		}
		return out
	}

	return collect(value)
}

func (s *buildState) unknownValue(key, value string) *CLIError {
	msg := formatUnrecognizedError(s.grammar, key, value, s.recognized)
	s.unrecognized = append(s.unrecognized, value)
	err := s.fail(&CLIError{
		Type:         errorUnknownToken,
		Message:      msg,
		Unrecognized: append([]string{}, s.unrecognized...),
		Recognized:   s.cloneRecognized(),
	})
	s.pendingUnknownErrs = append(s.pendingUnknownErrs, err)
	return nil
}

// formatUnrecognizedError creates a helpful error message for unrecognized tokens.
// It includes fuzzy matching suggestions, help hints, and recognized token context.
func formatUnrecognizedError(g *Grammar, axis, token string, recognized map[string][]string) string {
	var msg strings.Builder

	// Start with the basic error
	if axis != "" {
		msg.WriteString("unrecognized token for ")
		msg.WriteString(axis)
		msg.WriteString(": ")
	} else {
		msg.WriteString("unrecognized token: ")
	}
	msg.WriteString("\"")
	msg.WriteString(token)
	msg.WriteString("\"")

	// If the token is the name of a starter pack, the user likely meant to run
	// the pack rather than pass it as an axis token. Surface that hint. (Clean
	// pack expansion is handled earlier in app.go; this path is reached only
	// when the surrounding build still fails.)
	for _, p := range g.StarterPacks {
		if p.Name == token {
			msg.WriteString("\n\n\"")
			msg.WriteString(token)
			msg.WriteString("\" is a starter pack, not a token. Did you mean to run the pack?\n  bar starter ")
			msg.WriteString(token)
			break
		}
	}

	// Get candidates for fuzzy matching
	var candidates []string
	var helpCommand string

	if axis != "" {
		// Axis-specific suggestions
		candidates = g.GetValidTokensForAxis(axis)
		helpCommand = "bar help tokens " + axis
	} else {
		// Try task tokens first, then all axis tokens
		staticPrompts := g.GetAllTasks()
		axisTokens := g.GetAllAxisTokens()
		candidates = make([]string, 0, len(staticPrompts)+len(axisTokens))
		candidates = append(candidates, staticPrompts...)
		candidates = append(candidates, axisTokens...)
		helpCommand = "bar help tokens"
	}

	// Find fuzzy matches
	if len(candidates) > 0 {
		suggestions := fuzzyMatch(token, candidates, 2)
		if len(suggestions) > 0 {
			msg.WriteString("\n\nDid you mean one of these?")
			for _, suggestion := range suggestions {
				msg.WriteString("\n  • ")
				msg.WriteString(suggestion)
			}
		}
	}

	// Add help hint
	msg.WriteString("\n\nTo see all valid ")
	if axis != "" {
		msg.WriteString(axis)
		msg.WriteString(" ")
	}
	msg.WriteString("tokens:\n  ")
	msg.WriteString(helpCommand)

	// Inline lookup results (token-kind only, top 5)
	lookupResults := LookupTokens(token, g, "")
	var inlineResults []LookupResult
	for _, r := range lookupResults {
		if r.Kind == "token" {
			inlineResults = append(inlineResults, r)
			if len(inlineResults) >= 5 {
				break
			}
		}
	}
	if len(inlineResults) > 0 {
		msg.WriteString("\n\nLookup results:")
		for _, r := range inlineResults {
			msg.WriteString("\n  ")
			switch r.Tier {
			case 3:
				msg.WriteString("[T3]")
			case 2:
				msg.WriteString("[T2]")
			case 1:
				msg.WriteString("[T1]")
			case 0:
				msg.WriteString("[T0]")
			default:
				msg.WriteString("[BM]")
			}
			msg.WriteString(" ")
			msg.WriteString(r.Axis)
			msg.WriteString(":")
			msg.WriteString(r.Token)
			if r.Label != "" {
				msg.WriteString(" — ")
				msg.WriteString(r.Label)
			}
		}
	}

	// BNF grammar summary — bare tokens are the primary form; axis:token prefix is optional for scoping
	msg.WriteString("\n\nGrammar: bar build make fog mint bullets          ← bare tokens (common form)")
	msg.WriteString("\n         bar build make directional:fog method:mint  ← axis:token prefix (explicit scoping)")

	// Catalog search hint and tip
	msg.WriteString("\n\nTo search the full catalog:\n  bar lookup ")
	msg.WriteString(token)
	msg.WriteString("\n\nTip: bar help token <name> shows the full definition, heuristics, and distinctions. For disambiguation: bar guide <name>.")

	// Add recognized token context at the end (stripped by formatCombinedUnrecognizedError)
	if len(recognized) > 0 {
		msg.WriteString("\n\nSuccessfully recognized:")
		axisOrder := []string{"task", "completeness", "scope", "method", "form", "channel", "directional"}
		for _, axisName := range axisOrder {
			toks := recognized[axisName]
			if len(toks) == 0 {
				continue
			}
			msg.WriteString("\n  ")
			msg.WriteString(axisName)
			msg.WriteString(": ")
			msg.WriteString(strings.Join(toks, ", "))
		}
		for _, axisName := range []string{"voice", "audience", "tone", "intent", "persona"} {
			toks := recognized[axisName]
			if len(toks) == 0 {
				continue
			}
			msg.WriteString("\n  ")
			msg.WriteString(axisName)
			msg.WriteString(": ")
			msg.WriteString(strings.Join(toks, ", "))
		}
	}

	return msg.String()
}

// formatCombinedUnrecognizedError merges multiple unknown-token errors into one,
// with each token's error block followed by a single shared "Successfully recognized" footer.
func formatCombinedUnrecognizedError(errs []*CLIError, recognized map[string][]string) *CLIError {
	if len(errs) == 1 {
		errs[0].Recognized = recognized
		return errs[0]
	}

	var all []string
	for _, e := range errs {
		all = append(all, e.Unrecognized...)
	}

	var msg strings.Builder
	for i, e := range errs {
		if i > 0 {
			msg.WriteString("\n\n---")
		}
		msg.WriteString("\n")
		// Strip the per-error "Successfully recognized:" block — replaced by shared footer
		errMsg := e.Message
		if idx := strings.Index(errMsg, "\n\nSuccessfully recognized:"); idx >= 0 {
			errMsg = errMsg[:idx]
		}
		msg.WriteString(errMsg)
	}

	// Shared recognized footer
	if len(recognized) > 0 {
		msg.WriteString("\n\nSuccessfully recognized:")
		axisOrder := []string{"task", "completeness", "scope", "method", "form", "channel", "directional"}
		for _, axisName := range axisOrder {
			tokens := recognized[axisName]
			if len(tokens) == 0 {
				continue
			}
			msg.WriteString("\n  ")
			msg.WriteString(axisName)
			msg.WriteString(": ")
			msg.WriteString(strings.Join(tokens, ", "))
		}
		personaAxes := []string{"voice", "audience", "tone", "intent", "persona"}
		for _, axisName := range personaAxes {
			tokens := recognized[axisName]
			if len(tokens) == 0 {
				continue
			}
			msg.WriteString("\n  ")
			msg.WriteString(axisName)
			msg.WriteString(": ")
			msg.WriteString(strings.Join(tokens, ", "))
		}
	}

	return &CLIError{
		Type:         errorUnknownToken,
		Message:      strings.TrimPrefix(msg.String(), "\n"),
		Unrecognized: all,
		Recognized:   recognized,
	}
}

func (s *buildState) fail(err *CLIError) *CLIError {
	if err == nil {
		return nil
	}
	if err.Recognized == nil {
		err.Recognized = s.cloneRecognized()
	}
	if len(err.Unrecognized) == 0 && len(s.unrecognized) > 0 {
		err.Unrecognized = append([]string{}, s.unrecognized...)
	}
	return err
}

func (s *buildState) errorf(errType, format string, args ...any) *CLIError {
	return s.fail(errorf(errType, format, args...))
}

func (s *buildState) addRecognized(bucket string, tokens ...string) {
	if bucket == "" || len(tokens) == 0 {
		return
	}
	existing := s.recognized[bucket]
	for _, token := range tokens {
		if token == "" {
			continue
		}
		if !contains(existing, token) {
			existing = append(existing, token)
		}
	}
	s.recognized[bucket] = existing
}

func (s *buildState) cloneRecognized() map[string][]string {
	out := make(map[string][]string, len(s.recognized))
	for key, tokens := range s.recognized {
		dup := append([]string(nil), tokens...)
		sort.Strings(dup)
		out[key] = dup
	}
	return out
}

func (s *buildState) finalise() *CLIError {
	// Require explicit task token
	if s.static == "" {
		staticPrompts := s.grammar.GetAllTasks()
		var msg strings.Builder
		msg.WriteString("task is required\n\n")
		msg.WriteString("The task defines WHAT to do and must come FIRST in your token sequence,\n")
		msg.WriteString("before any completeness, scope, method, or form tokens.\n\n")

		// Build contextual example if user provided other tokens. Only include
		// completeness when the user set it explicitly — the default (full) must not
		// be reported as user-provided.
		var userTokens []string
		if s.completeness != "" && s.completenessExplicit {
			userTokens = append(userTokens, s.completeness)
		}
		userTokens = append(userTokens, s.scope...)
		userTokens = append(userTokens, s.method...)
		userTokens = append(userTokens, s.form...)
		userTokens = append(userTokens, s.channel...)
		if s.directional != "" {
			userTokens = append(userTokens, s.directional)
		}

		if len(userTokens) > 0 {
			msg.WriteString("You provided: ")
			msg.WriteString(strings.Join(userTokens, " "))
			msg.WriteString("\nTry: bar build <static-token> ")
			msg.WriteString(strings.Join(userTokens, " "))
			msg.WriteString(" --subject \"...\"\n\n")
		} else {
			msg.WriteString("Example: bar build <task-token> full code --subject \"...\"\n\n")
		}

		msg.WriteString("Available tasks:\n")
		for _, prompt := range staticPrompts {
			msg.WriteString("  ")
			msg.WriteString(prompt)
			if desc := s.grammar.Static.Descriptions[prompt]; desc != "" {
				msg.WriteString(" - ")
				msg.WriteString(desc)
			}
			msg.WriteString("\n")
		}
		msg.WriteString("\nRun 'bar help tokens task' to see all tasks with detailed descriptions.")
		return s.errorf(errorMissingStatic, "%s", msg.String())
	}

	// Sort scope and method for deterministic output while preserving initial order for text.
	s.scope = dedupeInOrder(s.scope)
	s.method = dedupeInOrder(s.method)

	// ADR-0153 T-1: if a form token declares a default completeness and the user has not
	// specified one explicitly, override the global default ("full") with the form's preferred default.
	if !s.completenessExplicit && len(s.form) > 0 {
		if override := s.grammar.FormDefaultCompletenessFor(s.form[0]); override != "" {
			s.completeness = override
		}
	}

	s.hydratedConstraints = s.buildHydratedConstraints()
	s.hydratedPersona = s.buildHydratedPersona()
	return nil
}

func (s *buildState) buildHydratedConstraints() []HydratedPromptlet {
	entries := make([]HydratedPromptlet, 0, 8)
	add := func(axis string, tokens []string) {
		for _, token := range tokens {
			canonical := strings.TrimSpace(token)
			if canonical == "" {
				continue
			}
			description := s.grammar.AxisDescription(axis, canonical)
			kanji := s.grammar.AxisKanji(axis, canonical)
			category := s.grammar.AxisCategory(axis, canonical)
			if parts, ok := s.joined[canonical]; ok {
				description, kanji = s.joinedDescription(axis, parts)
			}
			entries = append(entries, HydratedPromptlet{
				Axis:        axis,
				Token:       canonical,
				Description: description,
				Kanji:       kanji,
				Category:    category,
			})
		}
	}

	if s.topology != "" {
		add("topology", []string{s.topology})
	}
	if s.completeness != "" {
		add("completeness", []string{s.completeness})
	}
	if len(s.scope) > 0 {
		add("scope", s.scope)
	}
	if len(s.method) > 0 {
		add("method", s.method)
	}
	if len(s.form) > 0 {
		add("form", s.form)
	}
	if len(s.channel) > 0 {
		add("channel", s.channel)
	}
	if s.directional != "" {
		add("directional", []string{s.directional})
	}

	// ADR-0153 T-2: inject conflict notes for cautionary pairs that carry a render-time note.
	// For each active token, check cross-axis composition against other active tokens.
	dirKey := normalizeToken(s.directional)
	if s.completeness != "" && dirKey != "" {
		cac := s.grammar.CrossAxisCompositionFor("completeness", s.completeness)
		if pair, ok := cac["directional"]; ok {
			if note, ok := pair.CautionaryNotes[dirKey]; ok {
				for i, e := range entries {
					if e.Axis == "completeness" {
						entries[i].ConflictNote = note
						break
					}
				}
			}
		}
	}
	if len(s.form) > 0 && dirKey != "" {
		cac := s.grammar.CrossAxisCompositionFor("form", s.form[0])
		if pair, ok := cac["directional"]; ok {
			if note, ok := pair.CautionaryNotes[dirKey]; ok {
				for i, e := range entries {
					if e.Axis == "form" {
						entries[i].ConflictNote = note
						break
					}
				}
			}
		}
	}

	return entries
}

func (s *buildState) buildHydratedPersona() []HydratedPromptlet {
	entries := make([]HydratedPromptlet, 0, 5)
	if s.personaPreset != "" {
		description := s.personaPresetLabel
		if description == "" {
			if preset, ok := s.grammar.Persona.Presets[s.personaPreset]; ok {
				description = strings.TrimSpace(preset.Label)
			}
		}
		entries = append(entries, HydratedPromptlet{
			Axis:        "persona_preset",
			Token:       s.personaPreset,
			Description: description,
		})
	}
	add := func(axis, token string) {
		canonical := strings.TrimSpace(token)
		if canonical == "" {
			return
		}
		description := s.grammar.PersonaDescription(axis, canonical)
		kanji := s.grammar.PersonaKanji(axis, canonical)
		entries = append(entries, HydratedPromptlet{
			Axis:        axis,
			Token:       canonical,
			Description: description,
			Kanji:       kanji,
		})
	}

	if s.personaVoice != "" {
		add("voice", s.personaVoice)
	}
	if s.personaAudience != "" {
		add("audience", s.personaAudience)
	}
	if s.personaTone != "" {
		add("tone", s.personaTone)
	}
	if s.personaIntent != "" {
		add("intent", s.personaIntent)
	}

	return entries
}

func (s *buildState) toResult() *BuildResult {
	description := s.grammar.TaskDescription(s.static)
	if description == "" {
		description = s.static
	}
	task := "Task:\n  " + description

	constraints := make([]string, 0, len(s.hydratedConstraints))
	for _, entry := range s.hydratedConstraints {
		constraints = append(constraints, renderPromptlet(entry))
	}

	persona := PersonaResult{}
	if s.personaPreset != "" {
		persona.Preset = s.personaPreset
		label := s.personaPresetLabel
		if label == "" {
			if preset, ok := s.grammar.Persona.Presets[s.personaPreset]; ok {
				label = strings.TrimSpace(preset.Label)
			}
		}
		if label != "" {
			persona.PresetLabel = label
		}
	}
	if s.personaVoice != "" {
		persona.Voice = s.personaVoice
	}
	if s.personaAudience != "" {
		persona.Audience = s.personaAudience
	}
	if s.personaTone != "" {
		persona.Tone = s.personaTone
	}
	if s.personaIntent != "" {
		persona.Intent = s.personaIntent
	}

	result := &BuildResult{
		SchemaVersion:     s.grammar.SchemaVersion,
		ReferenceKey:               s.grammar.ReferenceKey,
		Preamble:                   s.grammar.Preamble,
		RequestLabels:              s.grammar.RequestLabels,
		AxisInteraction:            s.grammar.AxisInteraction,
		JoinInteraction:            s.joinInteraction(),
		PlanningDirective:          s.grammar.PlanningDirective,
		MetaInterpretationGuidance: s.grammar.MetaInterpretationGuidance,
		MutationInstruction:        s.grammar.MutationInstruction,
		LateralSeedBodySingular:    s.grammar.LateralSeedBodySingular,
		LateralSeedBodyPlural:      s.grammar.LateralSeedBodyPlural,
		SubjectFraming:             s.grammar.SubjectFraming,
		TokenLoading:               s.grammar.TokenLoading,
		EmbedLoading:               s.grammar.EmbedLoading,
		CompositionLoading:         s.grammar.CompositionLoading,
		Task:          task,
		Constraints:   constraints,
		Axes: AxesResult{
			Static:       s.static,
			Completeness: s.completeness,
			Scope:        cloneSlice(s.scope),
			Method:       cloneSlice(s.method),
			Form:         cloneSlice(s.form),
			Channel:      cloneSlice(s.channel),
			Directional:  s.directional,
		},
	}

	if persona != (PersonaResult{}) {
		result.Persona = persona
	}
	if len(s.hydratedConstraints) > 0 {
		result.HydratedConstraints = append([]HydratedPromptlet(nil), s.hydratedConstraints...)
		seen := make(map[string]struct{})
		axisDescs := make(map[string]string)
		for _, c := range s.hydratedConstraints {
			axis := strings.ToLower(strings.TrimSpace(c.Axis))
			if _, ok := seen[axis]; ok {
				continue
			}
			seen[axis] = struct{}{}
			if desc, exists := s.grammar.Axes.AxisDescriptions[axis]; exists && strings.TrimSpace(desc) != "" {
				axisDescs[axis] = desc
			}
		}
		if len(axisDescs) > 0 {
			result.AxisDescriptions = axisDescs
		}
	}
	if len(s.hydratedPersona) > 0 {
		result.HydratedPersona = append([]HydratedPromptlet(nil), s.hydratedPersona...)
	}

	// ADR-0227: populate active compositions from full token co-presence (all axes).
	if len(s.grammar.Compositions) > 0 {
		allTokens := make(map[string]struct{})
		if s.static != "" {
			allTokens[s.static] = struct{}{}
		}
		if s.topology != "" {
			allTokens[s.topology] = struct{}{}
		}
		if s.completeness != "" {
			allTokens[s.completeness] = struct{}{}
		}
		for _, tok := range s.scope {
			allTokens[tok] = struct{}{}
		}
		for _, tok := range s.method {
			allTokens[tok] = struct{}{}
		}
		for _, tok := range s.form {
			allTokens[tok] = struct{}{}
		}
		for _, tok := range s.channel {
			allTokens[tok] = struct{}{}
		}
		if s.directional != "" {
			allTokens[s.directional] = struct{}{}
		}
		// A joined token's parts count as present for composition rules.
		for _, parts := range s.joined {
			for _, part := range parts {
				allTokens[part] = struct{}{}
			}
		}
		if active := s.grammar.ActiveCompositions(allTokens); len(active) > 0 {
			result.ActiveCompositions = active
		}
	}

	return result
}

func renderPromptlet(p HydratedPromptlet) string {
	axis := axisHeading(p.Axis)
	token := strings.TrimSpace(p.Token)
	kanji := strings.TrimSpace(p.Kanji)
	description := strings.TrimSpace(p.Description)

	tokenWithKanji := token
	if kanji != "" {
		tokenWithKanji = fmt.Sprintf("%s %s", token, kanji)
	}

	switch {
	case token != "" && description != "":
		return fmt.Sprintf("%s (%s): %s", axis, tokenWithKanji, description)
	case token != "":
		return fmt.Sprintf("%s: %s", axis, tokenWithKanji)
	case description != "":
		return fmt.Sprintf("%s: %s", axis, description)
	default:
		return axis
	}
}

func axisHeading(axis string) string {
	axis = strings.TrimSpace(axis)
	if axis == "" {
		return ""
	}
	switch axis {
	case "persona_preset":
		return "Persona preset"
	default:
		return strings.ToUpper(axis[:1]) + axis[1:]
	}
}

func dedupeInOrder(in []string) []string {
	if len(in) == 0 {
		return in
	}
	out := make([]string, 0, len(in))
	seen := make(map[string]struct{})
	for _, token := range in {
		if _, ok := seen[token]; ok {
			continue
		}
		seen[token] = struct{}{}
		out = append(out, token)
	}
	return out
}

func cloneSlice(in []string) []string {
	if len(in) == 0 {
		return nil
	}
	out := make([]string, len(in))
	copy(out, in)
	return out
}

func contains(list []string, token string) bool {
	for _, item := range list {
		if item == token {
			return true
		}
	}
	return false
}

// joinedDescription tacks the parts' definitions together in order with ", together with "
// and concatenates their kanji.
func (s *buildState) joinedDescription(axis string, parts []string) (string, string) {
	return joinedDefinition(s.grammar, axis, parts)
}

// joinedDefinition is shared by bar build and bar step so a joined token reads the same in both.
func joinedDefinition(g *Grammar, axis string, parts []string) (string, string) {
	var desc, kanji strings.Builder
	for i, part := range parts {
		d := strings.TrimSpace(g.AxisDescription(axis, part))
		if i > 0 {
			desc.WriteString(", together with ")
			if d != "" {
				d = strings.ToLower(d[:1]) + d[1:]
			}
		}
		if i < len(parts)-1 {
			d = strings.TrimSuffix(d, ".")
		}
		desc.WriteString(d)
		kanji.WriteString(strings.TrimSpace(g.AxisKanji(axis, part)))
	}
	return desc.String(), kanji.String()
}

// joinInteraction returns the grammar's join sentence only when a joined token is active.
func (s *buildState) joinInteraction() string {
	if len(s.joined) == 0 {
		return ""
	}
	return s.grammar.JoinInteraction
}
