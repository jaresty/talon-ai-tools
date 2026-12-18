package barcli

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"sort"
	"strconv"
	"strings"
	"time"

	"github.com/jaresty/talon-ai-tools/internal/barcli/cli"
	"github.com/jaresty/talon-ai-tools/internal/updater"
)

const (
	topUsage = "usage: bar [build|shuffle|help|completion|preset|starter|sequence|tui|skills|install-skills|install-hooks]"

	buildHelpText = `usage: bar build <tokens>... [options]

Construct a structured prompt from shorthand tokens. A task token is required and
must come first (e.g. make, show, diff, plan) — the rest are optional axis tokens
(completeness, scope, method, form, channel, directional) and persona tokens.

Options:
  --subject TEXT        Content for the LLM to act on (or pipe via STDIN, or --input FILE).
  --input FILE          Read the subject from a file.
  --addendum TEXT       Task clarification applied alongside the subject.
  --seed-words N        Inject N random concrete nouns as a lateral creative seed (default 0 = off).
  --mutate              Perturb one random active non-task token's stance to generate a variant (off by default).
  --seed S              Seed for a reproducible --seed-words / --mutate selection (echoed to stderr).
  --embed               Inline each active token's description and composition prose instead of bar help fetch hints (on by default; kept for compatibility).
  --fetch               Emit bar help fetch hints instead of inline definitions (turns off the default --embed).
  --page N [--id ID] [--after CODE]
                        Select page N of the paged embedded output (implies --embed). Pages after page 1 need the CODE printed in the Next: line of the page before; copy that Next: line exactly.
  --output FILE         Write the prompt to a file instead of stdout.
  --json                Emit the structured build result as JSON.
  --grammar FILE        Use an alternate grammar JSON.
  --help, -h            Show this message.

Examples:
  bar build make full --subject "Fix onboarding"
  bar build diff branch --subject "Redis vs Postgres"
  bar build make --seed-words 2 --seed 42 --subject "Redesign the flow"

Discover tokens:
  bar lookup "<intent>"     Find tokens, packs, sequences, and flags by goal.
  bar help tokens           List all tasks, axes, and tokens.
  bar help llm              LLM-facing reference (sections via --section <name>).
`
)

// barVersion holds the current version of bar, set by main package
var barVersion = "dev"

// updateClient is the GitHub client for update checks (can be overridden for testing)
var updateClient updater.GitHubClient

// SetVersion sets the bar version (called from main package)
func SetVersion(version string) {
	barVersion = version
}

// SetUpdateClient sets the update client (used for testing)
func SetUpdateClient(client updater.GitHubClient) {
	if client == nil {
		updateClient = updater.NewGitHubClient()
	} else {
		updateClient = client
	}
}

func init() {
	// Initialize default GitHub client if not already set (e.g., by tests)
	if updateClient == nil {
		updateClient = updater.NewGitHubClient()
	}
}

// getUpdateOwner returns the GitHub owner for update checks
// Can be overridden via BAR_UPDATE_OWNER environment variable
func getUpdateOwner() string {
	if owner := os.Getenv("BAR_UPDATE_OWNER"); owner != "" {
		return owner
	}
	return "jaresty"
}

// getUpdateRepo returns the GitHub repository for update checks
// Can be overridden via BAR_UPDATE_REPO environment variable
func getUpdateRepo() string {
	if repo := os.Getenv("BAR_UPDATE_REPO"); repo != "" {
		return repo
	}
	return "talon-ai-tools"
}

var generalHelpText = strings.TrimSpace(`USAGE
  bar build <tokens>... [--subject TEXT|--input FILE] [--addendum TEXT] [--output FILE] [--json]
                        [--seed-words N] [--seed S]
  cat prompt.txt | bar build make focus steps fog

  bar shuffle [--subject TEXT|--input FILE] [--output FILE] [--json]
              [--seed N] [--include CATS] [--exclude CATS] [--fill 0.0-1.0] [--join 0.0-1.0]

  bar lookup <query> [--axis AXIS] [--json]

  bar step <token>[+<token>...]          take one token (or a "+"-joined token) as a lens for your next response

  bar help
  bar help tokens [section...] [--grammar PATH]
  bar help token <slug> [<slug>...]      one or more token names
  bar help composition <a>+<b>           members joined with "+", one composition
  bar tui [tokens...] [--grammar PATH] [--no-alt-screen]
  bar tui2 [tokens...]  (deprecated alias for bar tui)

   bar completion <shell> [--grammar PATH] [--output FILE]
      (shell = bash | zsh | fish)

    bar preset save <name> [--force]

   bar preset list
   bar preset show <name> [--json]
   bar preset use <name> [--json]
   bar preset delete <name> --force

    The CLI ships with an embedded prompt grammar. Use --grammar or
     BAR_GRAMMAR_PATH to point at alternate payloads for testing.
     Completion suggestions include the token category and a short description
     so shells can display richer context.

  TOKEN ORDER (SHORTHAND)



  1. Task                   (REQUIRED: 1 token)
  2. Completeness           (0..1)
  3. Scope                  (0..2)
  4. Method                 (0..3)
  5. Form                   (0..1)
  6. Channel                (0..1)
  7. Directional            (0..1)
  8. Persona hints / preset (voice, audience, tone, intent, persona=<preset>)

  After the first key=value override, *all* remaining tokens must be key=value.
  Enter tokens the way they appear in "bar help tokens": single words stay the
  same (for example "make", "focus"), while multi-word entries use dashed slugs
  such as "as-teacher" or "fly-rog". Label-form tokens (for example "as teacher")
  fail with an error that points to the slug. Key=value overrides accept canonical
  values like "scope=focus" as well as slug equivalents such as "directional=fly-rog".
  Use shell quotes when needed; completions list every value for convenience.

  QUICK NAVIGATION

    Use the skip sentinel "//next" to fast-forward persona/task stages:
      //next            Skip remaining persona hints and show tasks.
      //next:<stage>    Skip the named stage (static, scope, method, etc.).
    Skip tokens do not appear in "bar build" output—they only influence completion ordering.

  Sections accepted by "bar help tokens":

    static            Show only tasks (slug + canonical hints)
    axes              Show all contract axes (slug + canonical hints)
    topology          Show only topology axis tokens
    completeness      Show only completeness axis tokens
    scope             Show only scope axis tokens
    method            Show only method axis tokens
    form              Show only form axis tokens
    channel           Show only channel axis tokens
    directional       Show only directional axis tokens
    persona           Show persona presets and persona axes
    persona-presets   Show only persona presets
    persona-axes      Show only persona axes
    persona-intents   Show persona intents (slug + spoken hints)

 COMMANDS

  build        Construct a prompt recipe from shorthand tokens or key=value overrides.
                 Accepts subject via --subject, --input, or STDIN (piped).
                 Use --addendum to add task clarification alongside the subject.
                 Use --seed-words N to inject N random concrete nouns as a lateral
                 creative seed (default 0 = off); pair with --seed S for a
                 reproducible selection (the resolved seed is echoed to stderr).
  shuffle      Generate a random prompt by selecting tokens from available categories.
                 Use --seed for reproducible results, --include/--exclude to control categories,
                 and --fill to adjust inclusion probability (default 0.5).
    help         Show this message.
    help tokens  List available tasks, contract axes, persona presets, and multi-word tokens
                 using the exported prompt grammar.
    tui          Launch the command-centric prompt editor. Stage-based token selection teaches
                 the bar build grammar through direct interaction.
                 Use --no-alt-screen to keep the TUI in the primary terminal buffer.
    tui2         Deprecated alias for tui.
    completion   Emit shell completion scripts (bash, zsh, fish) informed by the exported grammar.
    preset       Manage cached build presets (save/list/show/use/delete) derived from the last

                 successful "bar build" invocation.
                 Use "bar preset use <name>" with --subject/--input or piped text to rebuild
                 the recipe against fresh subject content.
    skills          List or retrieve embedded bar skills. Skills are version-matched to the binary.
                 Use "bar skills list" to see available skills, "bar skills get <name>" to
                 print a skill's content to stdout.
    install-skills  Install the bar skill stub to ~/.claude/skills (default) for LLM discovery.
                 After install, Claude Code loads the stub via /bar, which instructs it to
                 call "bar skills get <name>" for version-matched skill content.
                 Use --location to specify a custom installation path, --dry-run to preview,
                 and --force to overwrite existing skills.
    install-hooks   Install a PostCompact Claude hook into ~/.claude/settings.json.
                 The hook injects the compaction summary back into the session so bar's
                 context is restored after compaction. Use --location to specify a custom
                 settings.json path.


  TOPICS & EXAMPLES


  List available tokens:           bar help tokens
  List only tasks:                  bar help tokens task
  List persona sections:           bar help tokens persona persona-intents
  Emit JSON for automation:        bar build --json make focus steps fog
  Supply subject content:          bar build make focus --subject "Fix onboarding"
  Add task clarification:          bar build make focus --subject "Fix onboarding" --addendum "keep under 100 words"
  Inject a lateral creative seed:  bar build make --seed-words 2 --seed 42
  Reuse a saved preset:            bar preset use daily-plan --subject "Daily sync status"
  Skip persona stage quickly:      bar build //next make full focus
   Mix shorthand with overrides:    bar build make focus method=steps directional=fog
    Inspect another grammar file:    bar help tokens --grammar /path/to/grammar.json
     Generate fish completions:       bar completion fish > ~/.config/fish/completions/bar.fish




  CONVERSATION LOOPS

    Start from the CLI and survey the grammar:
      bar help tokens                    # list all axes and tasks
      bar help tokens scope method       # focus on specific axes
      bar build make full focus          # assemble a prompt with shorthand

    Open bar tui to explore interactively:
      bar tui                            # stage-based token selection, live preview
      bar tui make full focus            # pre-seed tokens at launch
      bar tui --command "pbcopy"         # pre-fill the Run Command field

    Copy the equivalent bar build command from inside tui (Ctrl+Y or
    the copy keybinding), then paste back into the terminal to run
    non-interactively or save as a preset:
      bar preset save my-recipe --force

 Flags such as --grammar override the grammar JSON path when necessary.
`) + "\n\n"

// Run executes the bar CLI with the provided arguments and streams.

func Run(args []string, stdin io.Reader, stdout, stderr io.Writer) int {
	options, err := cli.Parse(args)
	if err != nil {
		writeError(stderr, err.Error())
		return 1
	}

	if options.Version {
		fmt.Fprintf(stdout, "bar version %s\n", barVersion)
		return 0
	}

	// Check for updates automatically (unless running update command itself)
	if options.Command != "update" {
		checkForUpdatesBackground(stderr)
	}

	if options.Command == "help" {
		return runHelp(options, stdout, stderr)
	}

	if options.Command == "completion" {
		return runCompletion(options, stdout, stderr)
	}

	if options.Command == "__complete" {
		return runCompletionEngine(options, stdout, stderr)
	}

	if options.Command == "preset" {
		return runPreset(options, stdin, stdout, stderr)
	}

	if options.Command == "tui" || options.Command == "tui2" {
		if options.Command == "tui2" {
			fmt.Fprintln(stderr, "bar tui2 is deprecated; use bar tui")
		}
		return runTUI2(options, stdin, stdout, stderr)
	}

	if options.Command == "shuffle" {
		return runShuffle(options, stdin, stdout, stderr)
	}

	if options.Command == "update" {
		return runUpdate(options, stdout, stderr)
	}

	if options.Command == "install-skills" {
		return runInstallSkills(options, stdout, stderr)
	}

	if options.Command == "skills" {
		return runSkills(options, stdout, stderr)
	}

	if options.Command == "install-agents" {
		return runInstallAgents(options, stdout, stderr)
	}

	if options.Command == "install-hooks" {
		return runInstallHooksCLI(options, stdout, stderr)
	}

	if options.Command == "starter" {
		return runStarter(options, stdout, stderr)
	}

	if options.Command == "lookup" {
		return runLookup(options, stdout, stderr)
	}

	if options.Command == "step" {
		return runStep(options, stdout, stderr)
	}

	if options.Command == "sequence" {
		return runSequence(options, stdout, stderr)
	}

	if options.Command == "guide" { // ADR-0237
		return runGuide(options, stdout, stderr)
	}

	if options.Command != "build" {
		writeError(stderr, topUsage)
		return 1
	}

	// `bar build --help` / `-h`: show build usage instead of parsing --help as a token.
	if options.Help {
		fmt.Fprint(stdout, buildHelpText)
		return 0
	}

	// Continuation of a saved paged build: `bar build --page N --id ID` needs neither
	// tokens nor subject, so it runs before the grammar and the prompt are read.
	if options.ID != "" && options.Page > 0 && len(options.Tokens) == 0 {
		return runEmbedContinuation(options, stdout, stderr)
	}

	grammar, loadErr := LoadGrammar(options.GrammarPath)

	if loadErr != nil {
		cliErr := &CLIError{Type: "io", Message: loadErr.Error()}
		emitError(cliErr, options.JSON, stdout, stderr)
		return 1
	}

	promptBody, promptErr := readPrompt(options, stdin)
	if promptErr != nil {
		cliErr := &CLIError{Type: "io", Message: promptErr.Error()}
		emitError(cliErr, options.JSON, stdout, stderr)
		return 1
	}

	// ADR-0161 Stage 1: detect compare mode (one axis with comma-separated variants).
	compareAxis, compareVariants, cleanedTokens, detectErr := DetectCompare(options.Tokens)
	if detectErr != nil {
		cliErr := &CLIError{Type: errorFormat, Message: detectErr.Error()}
		emitError(cliErr, options.JSON, stdout, stderr)
		return 1
	}

	if compareAxis != "" {
		compareText, compareErr := BuildCompare(grammar, cleanedTokens, compareAxis, compareVariants, promptBody, strings.TrimSpace(options.Addendum))
		if compareErr != nil {
			emitError(compareErr, options.JSON, stdout, stderr)
			return 1
		}
		if err := writeOutput(options.OutputPath, []byte(compareText), stdout); err != nil {
			cliErr := &CLIError{Type: "io", Message: err.Error()}
			emitError(cliErr, options.JSON, stdout, stderr)
			return 1
		}
		return 0
	}

	// Pack expansion: if a token matches a starter pack name, try substituting its expansion.
	// Only expand if Build succeeds after substitution — prevents expansion when the result
	// would still fail (e.g. conflicting tokens), and prevents masking other unrecognized tokens.
	if _, testErr := Build(grammar, options.Tokens); testErr != nil {
		for i, name := range options.Tokens {
			for _, p := range grammar.StarterPacks {
				if p.Name == name {
					expanded := strings.Fields(strings.TrimPrefix(p.Command, "bar build "))
					candidate := append(append([]string(nil), options.Tokens[:i]...), append(expanded, options.Tokens[i+1:]...)...)
					if _, err := Build(grammar, candidate); err == nil {
						fmt.Fprintf(stderr, "Expanding pack: %s → %s\n", name, p.Command)
						options.Tokens = candidate
					}
					break
				}
			}
		}
	}

	result, buildErr := Build(grammar, options.Tokens)
	if buildErr != nil {
		emitError(buildErr, options.JSON, stdout, stderr)
		return 1
	}

	result.Subject = promptBody
	result.Addendum = strings.TrimSpace(options.Addendum)
	result.Tokens = append([]string(nil), options.Tokens...)
	result.EmbedDefinitions = options.Embed || options.Page > 0 || os.Getenv("BAR_EMBED") == "1"

	// Lateral seed (opt-in via --seed-words): inject N random curated nouns.
	// Resolve the seed so an auto-generated run is echoed and thus replayable.
	if options.SeedWords > 0 {
		seed := options.Seed
		if seed == 0 {
			seed = time.Now().UnixNano()
		}
		result.LateralSeed = deriveLateralSeed(grammar.LateralSeedWords, seed, options.SeedWords)
		if len(result.LateralSeed) > 0 {
			fmt.Fprintf(stderr, "lateral seed: %d (%s)\n", seed, strings.Join(result.LateralSeed, ", "))
		}
	}

	// Mutation (opt-in via --mutate): perturb one randomly-chosen active
	// non-task token's stance. Resolve the seed so an auto-generated run is
	// echoed and thus replayable.
	if options.Mutate {
		seed := options.Seed
		if seed == 0 {
			seed = time.Now().UnixNano()
		}
		isTask := func(tok string) bool {
			if tok == "" {
				return false
			}
			if _, ok := grammar.Static.Profiles[tok]; ok {
				return true
			}
			_, ok := grammar.Static.Descriptions[tok]
			return ok
		}
		result.Mutation = deriveMutationLocus(result.Tokens, isTask, seed)
		if result.Mutation != "" {
			fmt.Fprintf(stderr, "mutation: %d (%s)\n", seed, result.Mutation)
		}
	}

	if result.EmbedDefinitions {
		// Save the build under its content id so the Next: command needs only --page and
		// --id; without saved state the Next: command carries the full original command.
		next := func(page int, after string) string {
			return fullBuildCommand(options.Tokens, result.Addendum, result.Subject, page, after)
		}
		if id := embedBuildID(result); saveEmbedBuild(id, result) == nil {
			next = func(page int, after string) string { return shortNextCommand(id, page, after) }
		}
		pages := paginateEmbedded(result, embedPageBudget, next)
		n := options.Page
		if n == 0 {
			n = 1
		}
		if n > len(pages) {
			cliErr := &CLIError{Type: "usage", Message: fmt.Sprintf("--page %d is out of range: this build has %d pages", n, len(pages))}
			emitError(cliErr, options.JSON, stdout, stderr)
			return 1
		}
		if err := checkContinuation(result, pages, n, options.After); err != nil {
			emitError(&CLIError{Type: "usage", Message: err.Error()}, options.JSON, stdout, stderr)
			return 1
		}
		result.PlainText = pages[n-1]
	} else {
		result.PlainText = RenderPlainText(result)
	}

	if err := saveLastBuild(result, options.Tokens); err != nil && !errors.Is(err, errStateDisabled) {
		fmt.Fprintf(stderr, "warning: failed to cache last build: %v\n", err)
	}

	if options.JSON {

		payload, err := json.MarshalIndent(result, "", "  ")
		if err != nil {
			cliErr := &CLIError{Type: "io", Message: err.Error()}
			emitError(cliErr, options.JSON, stdout, stderr)
			return 1
		}
		payload = append(payload, '\n')
		if err := writeOutput(options.OutputPath, payload, stdout); err != nil {
			cliErr := &CLIError{Type: "io", Message: err.Error()}
			emitError(cliErr, options.JSON, stdout, stderr)
			return 1
		}
		return 0
	}

	if err := writeOutput(options.OutputPath, []byte(result.PlainText), stdout); err != nil {
		cliErr := &CLIError{Type: "io", Message: err.Error()}
		emitError(cliErr, options.JSON, stdout, stderr)
		return 1
	}
	return 0
}

// runLookup implements the `bar lookup <query>` subcommand (ADR-0163).
//
//	bar lookup <query> [--axis AXIS] [--json]
func runLookup(opts *cli.Config, stdout, stderr io.Writer) int {
	query := ""
	if len(opts.Tokens) > 0 {
		query = opts.Tokens[0]
	}
	// ADR-0234: --subject/--addendum enable Mode B (discovery) without a positional query.
	// Without them, a query is still required.
	if query == "" && opts.Subject == "" && opts.Addendum == "" {
		writeError(stderr, "lookup requires a query argument\nUsage: bar lookup [<query>] [--axis AXIS] [--subject TEXT] [--addendum TEXT] [--json]")
		return 1
	}

	if opts.Axis != "" && !validLookupAxes[opts.Axis] {
		writeError(stderr, fmt.Sprintf("unknown axis %q; valid axes: task, topology, completeness, scope, method, form, channel, directional, voice, audience, tone, intent, presets", opts.Axis))
		return 1
	}

	grammar, err := LoadGrammar(opts.GrammarPath)
	if err != nil {
		writeError(stderr, fmt.Sprintf("load grammar: %v", err))
		return 1
	}

	axisFilter := opts.Axis
	var results []LookupResult
	if query != "" && opts.Subject == "" && opts.Addendum == "" {
		results = LookupTokens(query, grammar, axisFilter)
	} else {
		results = LookupTokensWithContext(query, grammar, axisFilter, opts.Subject, opts.Addendum)
	}

	if opts.JSON {
		type jsonSeqMember struct {
			Name      string `json:"name"`
			StepIndex int    `json:"step_index"`
		}
		type jsonResult struct {
			Axis         string          `json:"axis"`
			Token        string          `json:"token"`
			Label        string          `json:"label"`
			Kind         string          `json:"kind"`
			Command      string          `json:"command,omitempty"`
			Tier         int             `json:"tier"`
			Score        float64         `json:"score,omitempty"`
			ContextScore float64         `json:"context_score"`
			MatchedField string          `json:"matched_field"`
			MatchedText  string          `json:"matched_text"`
			Sequences    []jsonSeqMember `json:"sequences,omitempty"`
		}
		out := make([]jsonResult, len(results))
		for i, r := range results {
			var seqs []jsonSeqMember
			for _, m := range r.Sequences {
				seqs = append(seqs, jsonSeqMember{Name: m.Name, StepIndex: m.StepIndex})
			}
			out[i] = jsonResult{
				Axis:         r.Axis,
				Token:        r.Token,
				Label:        r.Label,
				Kind:         r.Kind,
				Command:      r.Command,
				Tier:         r.Tier,
				Score:        r.Score,
				ContextScore: r.ContextScore,
				MatchedField: r.MatchedField,
				MatchedText:  r.MatchedText,
				Sequences:    seqs,
			}
		}
		b, err := json.Marshal(out)
		if err != nil {
			writeError(stderr, fmt.Sprintf("marshal results: %v", err))
			return 1
		}
		fmt.Fprintln(stdout, string(b))
		return 0
	}

	tierBadge := func(tier int) string {
		switch tier {
		case 3:
			return "[T3]"
		case 2:
			return "[T2]"
		case 1:
			return "[T1]"
		case 0:
			return "[T0]"
		default:
			return "[BM]"
		}
	}
	for _, r := range results {
		line := tierBadge(r.Tier) + " " + r.Axis + ":" + r.Token
		if r.Label != "" {
			line += " — " + r.Label
		}
		rc := grammar.AxisRoutingConcept(r.Axis, r.Token)
		if rc == "" {
			rc = grammar.PersonaRoutingConcept(r.Axis, r.Token)
		}
		if rc != "" && !strings.EqualFold(rc, r.Label) {
			line += "  ↳ " + rc
		}
		switch r.Kind {
		case "pack":
			if r.Command != "" {
				line += "  → " + r.Command
			}
		case "sequence":
			if seq, ok := grammar.Sequences[r.Token]; ok {
				line += fmt.Sprintf("  [%d steps → bar sequence show %s]", len(seq.Steps), r.Token)
			}
		case "flag":
			if r.Command != "" {
				line += "  → " + r.Command
			}
		}
		if r.HasGuide {
			line += "  [guide]"
		}
		if r.MatchedField != "" && r.MatchedField != "bm25" && r.MatchedText != "" {
			line += fmt.Sprintf("  [matched %s: %q]", r.MatchedField, r.MatchedText)
		}
		if r.ContextScore > 0 {
			line += fmt.Sprintf("  [ctx: %.2f]", r.ContextScore)
		}
		if len(r.Sequences) > 0 {
			for _, m := range r.Sequences {
				total := 0
				if seq, ok := grammar.Sequences[m.Name]; ok {
					total = len(seq.Steps)
				}
				line += fmt.Sprintf("  [part of: %s step %d/%d]", m.Name, m.StepIndex+1, total)
			}
		}
		fmt.Fprintln(stdout, line)
	}
	if len(results) > 0 {
		fmt.Fprintln(stdout)
		hasSequence := false
		for _, r := range results {
			if r.Kind == "sequence" {
				hasSequence = true
				break
			}
		}
		tip := "Tip: bar help token <name> shows the full definition, heuristics, and distinctions for any token. For sequences: bar sequence show <name>. For disambiguation: bar guide <name>."
		if hasSequence {
			tip += " If the task requires exploration before planning, run bar help dispatch — parallel discovery can precede sequence execution."
		}
		fmt.Fprintln(stdout, tip)
	}
	return 0
}

// runStarter implements the `bar starter` subcommand (ADR-0144 Phase 2).
//
//	bar starter list          — print all pack names with one-line framings
//	bar starter <name>        — print the suggested bar build command (bare, pipeable)
//	bar starter <unknown>     — exit 1, print error mentioning the unknown name
func runStarter(opts *cli.Config, stdout, stderr io.Writer) int {
	grammar, loadErr := LoadGrammar(opts.GrammarPath)
	if loadErr != nil {
		writeError(stderr, fmt.Sprintf("error loading grammar: %v", loadErr))
		return 1
	}

	sub := ""
	if len(opts.Tokens) > 0 {
		sub = opts.Tokens[0]
	}

	if sub == "" {
		writeError(stderr, "usage: bar starter list\n       bar starter <name>")
		return 1
	}

	if sub == "list" {
		for _, p := range grammar.StarterPacks {
			fmt.Fprintf(stdout, "%-12s  %s\n", p.Name, p.Framing)
		}
		return 0
	}

	for _, p := range grammar.StarterPacks {
		if p.Name == sub {
			fmt.Fprintln(stdout, p.Command)
			return 0
		}
	}

	// Collect available names for the error message.
	names := make([]string, 0, len(grammar.StarterPacks))
	for _, p := range grammar.StarterPacks {
		names = append(names, p.Name)
	}
	writeError(stderr, fmt.Sprintf("unknown pack %q. Available: %s", sub, strings.Join(names, ", ")))
	return 1
}

func runHelp(opts *cli.Config, stdout, stderr io.Writer) int {

	if len(opts.Tokens) == 0 {
		fmt.Fprint(stdout, generalHelpText)
		return 0
	}

	topic := opts.Tokens[0]
	switch topic {
	case "tokens":
		filters, filterErr := parseTokenHelpFilters(opts.Tokens[1:])
		if filterErr != nil {
			writeError(stderr, filterErr.Error())
			fmt.Fprint(stdout, generalHelpText)
			return 1
		}

		grammar, err := LoadGrammar(opts.GrammarPath)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		renderTokensHelp(stdout, grammar, filters, opts.Plain)
		return 0
	case "sequences":
		grammar, err := LoadGrammar(opts.GrammarPath)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		renderSequencesHelp(stdout, grammar)
		return 0
	case "token":
		if len(opts.Tokens) < 2 {
			writeError(stderr, "usage: bar help token <slug> [<slug>...]")
			return 1
		}
		slugs := opts.Tokens[1:]
		grammar, err := LoadGrammar(opts.GrammarPath)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		// Render every operand in argument order. --skip applies per slug so a
		// batch of already-known tokens still collapses to confirmation lines.
		return emitBudgetedHelpBatch(stdout, stderr, helpBatch{
			noun:   "token",
			names:  slugs,
			skip:   opts.Skip,
			budget: opts.MaxBytes,
			render: func(w io.Writer, name string) error { return renderHelpToken(w, grammar, name) },
		})
	case "composition":
		operands := opts.Tokens[1:]
		grammar, err := LoadGrammar(opts.GrammarPath)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		// Composition members supplied as separate arguments are a plausible
		// mistake: if joining them with "+" names a real composition and none
		// of them is one itself, say so instead of printing the whole catalog.
		if len(operands) > 1 {
			joined := strings.Join(operands, "+")
			anyReal := false
			for _, comp := range grammar.Compositions {
				if slices.Contains(operands, comp.Name) {
					anyReal = true
				}
			}
			for _, comp := range grammar.Compositions {
				if comp.Name == joined && !anyReal {
					writeError(stderr, "composition names use \"+\" between members.")
					fmt.Fprintf(stderr, "Try: bar help composition %s\n", joined)
					return 1
				}
			}
		}
		if len(operands) == 0 {
			if err := renderHelpComposition(stdout, grammar, ""); err != nil {
				writeError(stderr, err.Error())
				return 1
			}
			return 0
		}
		return emitBudgetedHelpBatch(stdout, stderr, helpBatch{
			noun:   "composition",
			names:  operands,
			skip:   opts.Skip,
			budget: opts.MaxBytes,
			render: func(w io.Writer, name string) error { return renderHelpComposition(w, grammar, name) },
			// Every block is labelled, a lone name included: the loading rule counts
			// a part only when its heading appears in the same result as its end.
			label: true,
		})
	case "dispatch":
		sequenceName := ""
		if len(opts.Tokens) > 1 {
			sequenceName = opts.Tokens[1]
		}
		grammar, err := LoadGrammar(opts.GrammarPath)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		if err := renderDispatchHelp(stdout, grammar, sequenceName); err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		return 0
	case "llm", "reference":
		// Validate section if provided
		if opts.Section != "" {
			validSections := map[string]bool{
				"quickstart":   true,
				"architecture": true,
				"cheatsheet":   true,
				"tokens":       true,
				"persona":      true,
				"rules":        true,
				"patterns":     true,
				"heuristics":   true,
				"advanced":     true,
				"automation":   true,
				"starter":      true,
				"sequences":    true,
				"metadata":     true,
			}
			if !validSections[opts.Section] {
				writeError(stderr, fmt.Sprintf("unknown section %q (valid: quickstart, architecture, cheatsheet, tokens, persona, rules, patterns, heuristics, advanced, sequences, metadata)", opts.Section))
				return 1
			}
		}
		grammar, err := LoadGrammar(opts.GrammarPath)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		renderLLMHelp(stdout, grammar, opts.Section, opts.Compact)
		return 0
	default:
		// A token name supplied directly after `help` is a plausible mistake:
		// name the exact correction instead of falling back to general usage.
		if grammar, err := LoadGrammar(opts.GrammarPath); err == nil {
			known := make(map[string]struct{})
			for _, t := range grammar.GetAllAxisTokens() {
				known[t] = struct{}{}
			}
			if _, ok := known[topic]; ok {
				var cmds []string
				for _, t := range opts.Tokens {
					if _, ok := known[t]; ok {
						cmds = append(cmds, "bar help token "+t)
					}
				}
				writeError(stderr, fmt.Sprintf("%q is a token name; token help requires the \"token\" subcommand.", topic))
				fmt.Fprintf(stderr, "Try: %s\n", strings.Join(cmds, " && "))
				return 1
			}
		}
		writeError(stderr, fmt.Sprintf("unknown help topic %q", topic))
		fmt.Fprint(stdout, generalHelpText)
		return 1
	}
}

func runCompletion(opts *cli.Config, stdout, stderr io.Writer) int {
	if len(opts.Tokens) == 0 {
		writeError(stderr, "completion requires a shell (bash, zsh, or fish)")
		return 1
	}
	if len(opts.Tokens) > 1 {
		writeError(stderr, "completion accepts exactly one shell argument (bash, zsh, or fish)")
		return 1
	}

	shell := strings.ToLower(strings.TrimSpace(opts.Tokens[0]))
	grammar, err := LoadGrammar(opts.GrammarPath)
	if err != nil {
		writeError(stderr, err.Error())
		return 1
	}

	script, err := GenerateCompletionScript(shell, grammar)
	if err != nil {
		writeError(stderr, err.Error())
		return 1
	}

	if !strings.HasSuffix(script, "\n") {
		script += "\n"
	}
	if err := writeOutput(opts.OutputPath, []byte(script), stdout); err != nil {
		writeError(stderr, err.Error())
		return 1
	}
	return 0
}

func runPreset(opts *cli.Config, stdin io.Reader, stdout, stderr io.Writer) int {
	if len(opts.Tokens) == 0 {
		writeError(stderr, "preset requires a subcommand (save, list, show, use, delete)")
		fmt.Fprint(stdout, generalHelpText)
		return 1
	}

	sub := opts.Tokens[0]
	args := opts.Tokens[1:]

	switch sub {
	case "save":
		if len(args) == 0 {
			writeError(stderr, "preset save requires a name")
			return 1
		}
		build, err := loadLastBuild()
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		slug, err := savePreset(args[0], build, opts.Force)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		fmt.Fprintf(stdout, "Saved preset %q (%s)\n", args[0], slug)
		return 0
	case "list":
		summaries, err := listPresets()
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		if len(summaries) == 0 {
			fmt.Fprintln(stdout, "No presets saved.")
			return 0
		}
		writePresetTable(stdout, summaries)
		return 0
	case "show":
		if len(args) == 0 {
			writeError(stderr, "preset show requires a name")
			return 1
		}
		preset, _, err := loadPreset(args[0])
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		if opts.JSON {
			payload, err := json.MarshalIndent(preset, "", "  ")
			if err != nil {
				writeError(stderr, err.Error())
				return 1
			}
			payload = append(payload, '\n')
			if _, err := stdout.Write(payload); err != nil {
				writeError(stderr, err.Error())
				return 1
			}
			return 0
		}
		renderPresetDetails(stdout, preset)
		return 0
	case "use":
		if len(args) == 0 {
			writeError(stderr, "preset use requires a name")
			return 1
		}
		preset, _, err := loadPreset(args[0])
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}

		grammar, loadErr := LoadGrammar(opts.GrammarPath)
		if loadErr != nil {
			writeError(stderr, loadErr.Error())
			return 1
		}

		promptBody, promptErr := readPrompt(opts, stdin)
		if promptErr != nil {
			writeError(stderr, promptErr.Error())
			return 1
		}

		result, buildErr := Build(grammar, preset.Tokens)

		if buildErr != nil {
			emitError(buildErr, opts.JSON, stdout, stderr)
			return 1
		}

		result.Subject = promptBody
		result.Tokens = append([]string(nil), preset.Tokens...)
		result.PlainText = RenderPlainText(result)

		if err := saveLastBuild(result, preset.Tokens); err != nil && !errors.Is(err, errStateDisabled) {
			fmt.Fprintf(stderr, "warning: failed to cache last build: %v\n", err)
		}

		if opts.JSON {
			payload, err := json.MarshalIndent(result, "", "  ")
			if err != nil {
				writeError(stderr, err.Error())
				return 1
			}
			payload = append(payload, '\n')
			if err := writeOutput(opts.OutputPath, payload, stdout); err != nil {
				writeError(stderr, err.Error())
				return 1
			}
			return 0
		}

		if err := writeOutput(opts.OutputPath, []byte(result.PlainText), stdout); err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		return 0
	case "delete":
		if len(args) == 0 {
			writeError(stderr, "preset delete requires a name")
			return 1
		}
		if !opts.Force {
			writeError(stderr, "preset delete requires --force confirmation")
			return 1
		}
		_, err := deletePreset(args[0], opts.Force)
		if err != nil {
			writeError(stderr, err.Error())
			return 1
		}
		fmt.Fprintf(stdout, "Deleted preset %q\n", args[0])
		return 0
	default:
		writeError(stderr, fmt.Sprintf("unknown preset subcommand %q", sub))
		fmt.Fprint(stdout, generalHelpText)
		return 1
	}
}

func runShuffle(opts *cli.Config, stdin io.Reader, stdout, stderr io.Writer) int {
	grammar, loadErr := LoadGrammar(opts.GrammarPath)
	if loadErr != nil {
		cliErr := &CLIError{Type: "io", Message: loadErr.Error()}
		emitError(cliErr, opts.JSON, stdout, stderr)
		return 1
	}

	promptBody, promptErr := readPrompt(opts, stdin)
	if promptErr != nil {
		cliErr := &CLIError{Type: "io", Message: promptErr.Error()}
		emitError(cliErr, opts.JSON, stdout, stderr)
		return 1
	}

	shuffleOpts := ShuffleOptions{
		Seed:    opts.Seed,
		Include: opts.Include,
		Exclude: opts.Exclude,
		Fill:    opts.Fill,
		Join:    opts.Join,
		Subject: promptBody,
	}

	result, shuffleErr := Shuffle(grammar, shuffleOpts)
	if shuffleErr != nil {
		emitError(shuffleErr, opts.JSON, stdout, stderr)
		return 1
	}
	// Embed definitions by default, as bar build does; --fetch turns it off.
	result.EmbedDefinitions = opts.Embed || os.Getenv("BAR_EMBED") == "1"
	result.PlainText = RenderPlainText(result)

	if opts.JSON {
		payload, err := json.MarshalIndent(result, "", "  ")
		if err != nil {
			cliErr := &CLIError{Type: "io", Message: err.Error()}
			emitError(cliErr, opts.JSON, stdout, stderr)
			return 1
		}
		payload = append(payload, '\n')
		if err := writeOutput(opts.OutputPath, payload, stdout); err != nil {
			cliErr := &CLIError{Type: "io", Message: err.Error()}
			emitError(cliErr, opts.JSON, stdout, stderr)
			return 1
		}
		return 0
	}

	if err := writeOutput(opts.OutputPath, []byte(result.PlainText), stdout); err != nil {
		cliErr := &CLIError{Type: "io", Message: err.Error()}
		emitError(cliErr, opts.JSON, stdout, stderr)
		return 1
	}
	return 0
}

func runUpdate(opts *cli.Config, stdout, stderr io.Writer) int {
	updateHelpText := strings.TrimSpace(`
USAGE
  bar update <verb> [options]

VERBS
  check       Check for available updates to bar CLI
  install     Install the latest version or a specific version
  rollback    Revert to a previous version

OPTIONS
  --help, -h  Show this help message

EXAMPLES
  bar update check
  bar update install
  bar update rollback
`) + "\n"

	if opts.Help || len(opts.Tokens) == 0 {
		fmt.Fprint(stdout, updateHelpText)
		return 0
	}

	verb := opts.Tokens[0]
	switch verb {
	case "check":
		return runUpdateCheck(stdout, stderr)
	case "install":
		return runUpdateInstall(stdout, stderr)
	case "rollback":
		return runUpdateRollback(stdout, stderr)
	default:
		writeError(stderr, fmt.Sprintf("unknown update verb %q", verb))
		fmt.Fprint(stdout, updateHelpText)
		return 1
	}
}

func runUpdateCheck(stdout, stderr io.Writer) int {
	checker := &updater.UpdateChecker{
		Client:         updateClient,
		CurrentVersion: barVersion,
		Owner:          getUpdateOwner(),
		Repo:           getUpdateRepo(),
	}

	ctx := context.Background()
	available, latestVersion, err := checker.CheckForUpdate(ctx)
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to check for updates: %v", err))
		return 1
	}

	if available {
		fmt.Fprintf(stdout, "A new version is available: %s (current: %s)\n", latestVersion, barVersion)
		fmt.Fprintf(stdout, "Run 'bar update install' to upgrade.\n")
	} else if latestVersion != "" {
		// Show current version since it's equal to or newer than latest release
		fmt.Fprintf(stdout, "You are already on the latest version: %s\n", barVersion)
	} else {
		fmt.Fprintf(stdout, "No releases available (current version: %s)\n", barVersion)
	}

	return 0
}

func runUpdateInstall(stdout, stderr io.Writer) int {
	ctx := context.Background()

	// Check for updates first
	checker := &updater.UpdateChecker{
		Client:         updateClient,
		CurrentVersion: barVersion,
		Owner:          getUpdateOwner(),
		Repo:           getUpdateRepo(),
	}

	available, latestVersion, err := checker.CheckForUpdate(ctx)
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to check for updates: %v", err))
		return 1
	}

	// Check if there are no releases available at all
	if latestVersion == "" {
		writeError(stderr, "no releases available to install")
		return 1
	}

	if !available {
		fmt.Fprintf(stdout, "Already on the latest version: %s\n", latestVersion)
		return 0
	}

	fmt.Fprintf(stdout, "Installing version %s...\n", latestVersion)

	// Extract version number from tag (e.g., "bar-v0.3.0" -> "0.3.0")
	version := strings.TrimPrefix(latestVersion, "bar-v")

	// Get download URL for the asset
	// Asset name format: bar_VERSION_OS_ARCH.tar.gz (e.g., bar_0.3.0_darwin_arm64.tar.gz)
	assetName := updater.GetAssetName(runtime.GOOS, runtime.GOARCH, version)

	httpClient, ok := updateClient.(*updater.HTTPGitHubClient)
	if !ok {
		writeError(stderr, "update install requires real GitHub client")
		return 1
	}

	downloadURL, err := httpClient.GetAssetDownloadURL(ctx, getUpdateOwner(), getUpdateRepo(), assetName)
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to get download URL: %v", err))
		return 1
	}

	// Download the artifact
	tmpDir, err := os.MkdirTemp("", "bar-update-")
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to create temp directory: %v", err))
		return 1
	}
	defer os.RemoveAll(tmpDir)

	// Download the tar.gz archive
	archivePath := filepath.Join(tmpDir, assetName)

	downloader := &updater.ArtifactDownloader{
		Client: httpClient.HTTPClient,
	}

	fmt.Fprintf(stdout, "Downloading %s...\n", assetName)
	if err := downloader.Download(ctx, downloadURL, archivePath); err != nil {
		writeError(stderr, fmt.Sprintf("failed to download artifact: %v", err))
		return 1
	}

	// Extract the tar.gz archive
	extractDir := filepath.Join(tmpDir, "extracted")
	if err := os.MkdirAll(extractDir, 0755); err != nil {
		writeError(stderr, fmt.Sprintf("failed to create extraction directory: %v", err))
		return 1
	}

	fmt.Fprintf(stdout, "Extracting archive...\n")
	if err := updater.ExtractTarGz(archivePath, extractDir); err != nil {
		writeError(stderr, fmt.Sprintf("failed to extract archive: %v", err))
		return 1
	}

	// The binary should be at extractDir/bar
	downloadPath := filepath.Join(extractDir, "bar")

	// Download checksums.txt for verification
	checksumsURL, err := httpClient.GetAssetDownloadURL(ctx, getUpdateOwner(), getUpdateRepo(), "checksums.txt")
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to get checksums download URL: %v", err))
		return 1
	}

	checksumsPath := filepath.Join(tmpDir, "checksums.txt")
	fmt.Fprintf(stdout, "Downloading checksums...\n")
	if err := downloader.Download(ctx, checksumsURL, checksumsPath); err != nil {
		writeError(stderr, fmt.Sprintf("failed to download checksums: %v", err))
		return 1
	}

	// Read and parse checksums
	checksumsData, err := os.ReadFile(checksumsPath)
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to read checksums file: %v", err))
		return 1
	}

	checksums, err := updater.ParseChecksums(string(checksumsData))
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to parse checksums: %v", err))
		return 1
	}

	// Verify the downloaded binary
	expectedHash, ok := checksums[assetName]
	if !ok {
		writeError(stderr, fmt.Sprintf("checksum not found for %s", assetName))
		return 1
	}

	fmt.Fprintf(stdout, "Verifying checksum...\n")
	verifier := &updater.ChecksumVerifier{}
	if err := verifier.VerifySHA256(archivePath, expectedHash); err != nil {
		writeError(stderr, fmt.Sprintf("checksum verification failed: %v", err))
		return 1
	}

	// Get current binary path
	currentBinary, err := os.Executable()
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to determine current binary path: %v", err))
		return 1
	}

	// Install the new binary
	backupDir := filepath.Join(os.TempDir(), "bar-backups")
	installer := &updater.BinaryInstaller{
		BackupDir: backupDir,
	}

	fmt.Fprintf(stdout, "Installing new binary...\n")
	if err := installer.Install(ctx, downloadPath, currentBinary); err != nil {
		writeError(stderr, fmt.Sprintf("failed to install binary: %v", err))
		return 1
	}

	fmt.Fprintf(stdout, "Successfully updated to version %s\n", latestVersion)
	fmt.Fprintf(stdout, "Backup saved to: %s\n", backupDir)

	// Clear the update cache so the next invocation doesn't show a stale "update available" message.
	_ = updater.NewUpdateCache().Write(updater.UpdateInfo{
		Available:     false,
		LatestVersion: latestVersion,
		CheckedAt:     time.Now(),
	})

	return 0
}

func runUpdateRollback(stdout, stderr io.Writer) int {
	ctx := context.Background()

	// Get current binary path
	currentBinary, err := os.Executable()
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to determine current binary path: %v", err))
		return 1
	}

	// Use same backup directory as install
	backupDir := filepath.Join(os.TempDir(), "bar-backups")
	installer := &updater.BinaryInstaller{
		BackupDir: backupDir,
	}

	// List available backups to show user what's available
	backups, err := installer.ListBackups()
	if err != nil {
		writeError(stderr, fmt.Sprintf("failed to list backups: %v", err))
		return 1
	}

	if len(backups) == 0 {
		writeError(stderr, "no backups available for rollback")
		fmt.Fprintf(stdout, "Run 'bar update install' first to create a backup before updating.\n")
		return 1
	}

	fmt.Fprintf(stdout, "Found %d backup(s). Rolling back to most recent backup...\n", len(backups))

	// Perform rollback
	if err := installer.Rollback(ctx, currentBinary); err != nil {
		writeError(stderr, fmt.Sprintf("failed to rollback: %v", err))
		return 1
	}

	fmt.Fprintf(stdout, "Successfully rolled back to previous version\n")
	fmt.Fprintf(stdout, "Backup directory: %s\n", backupDir)

	return 0
}

func checkForUpdatesBackground(stderr io.Writer) {
	// Skip if update client not set (e.g., in tests)
	if updateClient == nil {
		return
	}

	cache := updater.NewUpdateCache()

	// Check at most once per 24 hours
	if !cache.ShouldCheck(24 * time.Hour) {
		// Check if cached info shows an update is available.
		// Guard against stale cache: if the user updated since the cache was written,
		// the current binary may already be >= the cached latest version.
		info, err := cache.Read()
		if err == nil && info.Available && updater.CompareVersions(barVersion, info.LatestVersion) < 0 {
			fmt.Fprintf(stderr, "New bar version %s available. Run 'bar update install' to upgrade.\n", info.LatestVersion)
		}
		return
	}

	// Perform update check
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancel()

	checker := &updater.UpdateChecker{
		Client:         updateClient,
		CurrentVersion: barVersion,
		Owner:          getUpdateOwner(),
		Repo:           getUpdateRepo(),
	}

	available, latestVersion, err := checker.CheckForUpdate(ctx)
	if err != nil {
		// Silent failure - don't interrupt user's command with errors
		return
	}

	// Cache the result
	info := updater.UpdateInfo{
		Available:     available,
		LatestVersion: latestVersion,
		CheckedAt:     time.Now(),
	}
	_ = cache.Write(info) // Ignore cache write errors

	// Notify user if update is available
	if available {
		fmt.Fprintf(stderr, "New bar version %s available. Run 'bar update install' to upgrade.\n", latestVersion)
	}
}

func parseTokenHelpFilters(sections []string) (map[string]bool, error) {

	if len(sections) == 0 {
		return nil, nil
	}

	filters := make(map[string]bool)
	for _, raw := range sections {
		section := strings.ToLower(strings.TrimSpace(raw))
		if section == "" {
			continue
		}

		switch section {
		case "task":
			filters["task"] = true
		case "axes":
			filters["axes"] = true
		case "topology", "completeness", "scope", "method", "form", "channel", "directional":
			filters["axis:"+section] = true
		case "persona":
			filters["persona-presets"] = true
			filters["persona-axes"] = true
		case "persona-presets":
			filters["persona-presets"] = true
		case "persona-axes":
			filters["persona-axes"] = true
		case "persona-intents":
			filters["persona-intents"] = true
		default:
			return nil, fmt.Errorf("unknown tokens help section %q", raw)
		}
	}

	if len(filters) == 0 {
		return nil, nil
	}

	return filters, nil
}

func renderTokensHelp(w io.Writer, grammar *Grammar, filters map[string]bool, plain bool) {
	shouldShow := func(key string) bool {
		if len(filters) == 0 {
			return true
		}
		return filters[key]
	}

	printed := false
	writeHeader := func(header string) {
		if plain {
			return
		}
		if printed {
			fmt.Fprintln(w)
		}
		fmt.Fprintln(w, header)
		printed = true
	}

	if shouldShow("task") {
		writeHeader("TASKS")
		staticNames := make([]string, 0, len(grammar.Static.Profiles))
		for name := range grammar.Static.Profiles {
			staticNames = append(staticNames, name)
		}
		sort.Strings(staticNames)
		if len(staticNames) == 0 {
			if !plain {
				fmt.Fprintln(w, "  (none)")
			}
		} else {
			for _, name := range staticNames {
				slug := grammar.slugForToken(name)
				if slug == "" {
					slug = name
				}
				if plain {
					label := grammar.TaskLabel(name)
					heuristics := strings.Join(grammar.TaskHeuristics(name), ",")
					var distParts []string
					if meta := grammar.TaskMetadataFor(name); meta != nil {
						for _, d := range meta.Distinctions {
							distParts = append(distParts, d.Token+":"+d.Note)
						}
					}
					distinctions := strings.Join(distParts, "|")
					fmt.Fprintf(w, "task:%s\t%s\t%s\t%s\n", slug, label, heuristics, distinctions)
					continue
				}
				label := grammar.TaskLabel(name)
				desc := strings.TrimSpace(grammar.TaskDescription(name))
				if desc == "" {
					desc = "(no description)"
				}
				display := name
				if slug != "" && slug != name {
					display = fmt.Sprintf("%s (canonical: %s)", slug, name)
				}
				if label != "" {
					fmt.Fprintf(w, "  - %s [%s]: %s\n", display, label, desc)
				} else {
					fmt.Fprintf(w, "  - %s: %s\n", display, desc)
				}
				if meta := grammar.TaskMetadataFor(name); meta != nil && len(meta.Distinctions) > 0 {
					// ADR-0154: show first distinction as inline hint
					d := meta.Distinctions[0]
					fmt.Fprintf(w, "    ↳ vs %s: %s\n", d.Token, d.Note)
				}
			}
		}
	}

	// Check if any axis filters are present
	hasAxisFilters := false
	for key := range filters {
		if strings.HasPrefix(key, "axis:") {
			hasAxisFilters = true
			break
		}
	}

	if shouldShow("axes") || hasAxisFilters {
		// Use canonical ordering from tui_tokens.go
		orderedAxes := []string{"topology", "completeness", "scope", "method", "form", "channel", "directional"}

		// Add any additional axes from grammar that aren't in the canonical list
		seenAxes := make(map[string]bool)
		for _, axis := range orderedAxes {
			seenAxes[axis] = true
		}
		for axis := range grammar.Axes.Definitions {
			if !seenAxes[axis] {
				orderedAxes = append(orderedAxes, axis)
				seenAxes[axis] = true
			}
		}

		// Filter axes based on what should be shown
		axesToShow := make([]string, 0)
		for _, axis := range orderedAxes {
			if _, exists := grammar.Axes.Definitions[axis]; !exists {
				continue
			}
			// Show if:
			// - No filters (show all)
			// - "axes" filter is set
			// - Specific axis filter is set
			if len(filters) == 0 || filters["axes"] || filters["axis:"+axis] {
				axesToShow = append(axesToShow, axis)
			}
		}

		if len(axesToShow) > 0 {
			writeHeader("CONTRACT AXES")
		}

		if len(axesToShow) == 0 {
			if len(filters) == 0 || filters["axes"] {
				fmt.Fprintln(w, "  (none)")
			}
		} else {
			for _, axis := range axesToShow {
				tokenSet := make(map[string]struct{})
				for token := range grammar.Axes.Definitions[axis] {
					tokenSet[token] = struct{}{}
				}
				if list := grammar.Axes.ListTokens[axis]; len(list) > 0 {
					for _, token := range list {
						tokenSet[token] = struct{}{}
					}
				}
				tokens := make([]string, 0, len(tokenSet))
				for token := range tokenSet {
					tokens = append(tokens, token)
				}
				sort.Strings(tokens)
				if !plain {
					fmt.Fprintf(w, "  %s:\n", axis)
				}
				for _, token := range tokens {
					slug := grammar.slugForToken(token)
					if slug == "" {
						slug = token
					}
					if plain {
						label := grammar.AxisLabel(axis, token)
						heuristics := strings.Join(grammar.AxisTokenHeuristics(axis, token), ",")
						var distParts []string
						if meta := grammar.AxisMetadataFor(axis, token); meta != nil {
							for _, d := range meta.Distinctions {
								distParts = append(distParts, d.Token+":"+d.Note)
							}
						}
						distinctions := strings.Join(distParts, "|")
						fmt.Fprintf(w, "%s:%s\t%s\t%s\t%s\n", axis, slug, label, heuristics, distinctions)
						continue
					}
					display := token
					if slug != "" && slug != token {
						display = fmt.Sprintf("%s (canonical: %s)", slug, token)
					}
					label := grammar.AxisLabel(axis, token)
					desc := strings.TrimSpace(grammar.AxisDescription(axis, token))
					if label != "" {
						fmt.Fprintf(w, "    • %s [%s]\n", display, label)
						if desc != "" {
							fmt.Fprintf(w, "      %s\n", desc)
						}
					} else if desc == "" {
						fmt.Fprintf(w, "    • %s\n", display)
					} else {
						fmt.Fprintf(w, "    • %s: %s\n", display, desc)
					}
				}
			}
		}
	}

	if shouldShow("persona-presets") {
		writeHeader("PERSONA PRESETS")
		presetNames := make([]string, 0, len(grammar.Persona.Presets))
		for name := range grammar.Persona.Presets {
			presetNames = append(presetNames, name)
		}
		sort.Strings(presetNames)
		if len(presetNames) == 0 {
			if !plain {
				fmt.Fprintln(w, "  (none)")
			}
		} else {
			readField := func(value *string) string {
				if value == nil {
					return ""
				}
				return strings.TrimSpace(*value)
			}
			for _, name := range presetNames {
				if plain {
					slug := strings.TrimSpace(grammar.slugForToken(fmt.Sprintf("persona=%s", name)))
					if slug == "" {
						slug = name
					}
					preset := grammar.Persona.Presets[name]
					presetLabel := strings.TrimSpace(preset.Label)
					var hParts, dParts []string
					if meta := grammar.PersonaMetadataFor("presets", name); meta != nil {
						hParts = meta.Heuristics
						for _, d := range meta.Distinctions {
							dParts = append(dParts, d.Token+":"+d.Note)
						}
					}
					fmt.Fprintf(w, "persona:%s\t%s\t%s\t%s\n", slug, presetLabel, strings.Join(hParts, ","), strings.Join(dParts, "|"))
					continue
				}
				preset := grammar.Persona.Presets[name]
				label := strings.TrimSpace(preset.Label)
				if label == "" {
					label = name
				}
				slug := strings.TrimSpace(grammar.slugForToken(fmt.Sprintf("persona=%s", name)))
				spoken := readField(preset.Spoken)

				displayParts := []string{fmt.Sprintf("persona %s", name)}
				if slug != "" {
					displayParts = append(displayParts, fmt.Sprintf("slug: %s", slug))
				}
				if spoken != "" {
					displayParts = append(displayParts, fmt.Sprintf("say: persona %s", spoken))
				}

				fmt.Fprintf(w, "  - %s — %s\n", strings.Join(displayParts, " | "), label)

				stanceBits := make([]string, 0, 3)
				if voice := readField(preset.Voice); voice != "" {
					stanceBits = append(stanceBits, fmt.Sprintf("voice: %s", voice))
				}
				if audience := readField(preset.Audience); audience != "" {
					stanceBits = append(stanceBits, fmt.Sprintf("audience: %s", audience))
				}
				if tone := readField(preset.Tone); tone != "" {
					stanceBits = append(stanceBits, fmt.Sprintf("tone: %s", tone))
				}
				if len(stanceBits) > 0 {
					fmt.Fprintf(w, "    • %s\n", strings.Join(stanceBits, " · "))
				}
			}
		}
	}

	if shouldShow("persona-axes") {
		writeHeader("PERSONA AXES (voice, audience, tone)")
		allowedPersonaAxes := map[string]bool{"voice": true, "audience": true, "tone": true}
		personaAxes := make([]string, 0, len(grammar.Persona.Axes))
		for axis := range grammar.Persona.Axes {
			axisKey := strings.ToLower(strings.TrimSpace(axis))
			if !allowedPersonaAxes[axisKey] {
				continue
			}
			personaAxes = append(personaAxes, axisKey)
		}
		sort.Strings(personaAxes)
		if len(personaAxes) == 0 {
			if !plain {
				fmt.Fprintln(w, "  (none)")
			}
		} else {
			for _, axis := range personaAxes {
				tokens := append([]string(nil), grammar.Persona.Axes[axis]...)
				sort.Strings(tokens)
				if !plain {
					fmt.Fprintf(w, "  %s:\n", axis)
				}
				for _, token := range tokens {
					display := strings.TrimSpace(token)
					slug := strings.TrimSpace(grammar.slugForToken(token))
					if plain {
						if slug == "" || strings.EqualFold(slug, display) {
							slug = display
						}
						axisLabel := grammar.PersonaLabel(axis, token)
						var hParts, dParts []string
						if meta := grammar.PersonaMetadataFor(axis, token); meta != nil {
							hParts = meta.Heuristics
							for _, d := range meta.Distinctions {
								dParts = append(dParts, d.Token+":"+d.Note)
							}
						}
						fmt.Fprintf(w, "%s:%s\t%s\t%s\t%s\n", axis, slug, axisLabel, strings.Join(hParts, ","), strings.Join(dParts, "|"))
						continue
					}
					displayParts := []string{display}
					if slug != "" && !strings.EqualFold(slug, display) {
						displayParts = append(displayParts, fmt.Sprintf("slug: %s", slug))
					}
					desc := strings.TrimSpace(grammar.PersonaDescription(axis, token))
					joined := strings.Join(displayParts, " | ")
					if desc == "" {
						fmt.Fprintf(w, "    • %s\n", joined)
					} else {
						fmt.Fprintf(w, "    • %s: %s\n", joined, desc)
					}
				}
			}
		}
	}

	if shouldShow("persona-intents") {
		intents, ok := grammar.Persona.Intent.AxisTokens["intent"]
		if !ok {
			intents = nil
		}
		intentTokens := append([]string(nil), intents...)
		sort.Strings(intentTokens)
		writeHeader("PERSONA INTENTS (why)")
		if len(intentTokens) == 0 {
			if !plain {
				fmt.Fprintln(w, "  (none)")
			}
		} else {
			for _, token := range intentTokens {
				display := strings.TrimSpace(token)
				slug := strings.TrimSpace(grammar.slugForToken(token))
				if plain {
					if slug == "" || strings.EqualFold(slug, display) {
						slug = display
					}
					intentLabel := grammar.PersonaLabel("intent", token)
					var hParts, dParts []string
					if meta := grammar.PersonaMetadataFor("intent", token); meta != nil {
						hParts = meta.Heuristics
						for _, d := range meta.Distinctions {
							dParts = append(dParts, d.Token+":"+d.Note)
						}
					}
					fmt.Fprintf(w, "intent:%s\t%s\t%s\t%s\n", slug, intentLabel, strings.Join(hParts, ","), strings.Join(dParts, "|"))
					continue
				}
				displayParts := []string{display}
				if slug != "" && !strings.EqualFold(slug, display) {
					displayParts = append(displayParts, fmt.Sprintf("slug: %s", slug))
				}
				desc := strings.TrimSpace(grammar.PersonaDescription("intent", token))
				joined := strings.Join(displayParts, " | ")
				if desc == "" {
					fmt.Fprintf(w, "  • %s\n", joined)
				} else {
					fmt.Fprintf(w, "  • %s: %s\n", joined, desc)
				}
			}
		}
	}

	if !plain {
		if printed {
			fmt.Fprintln(w)
		}
		fmt.Fprintln(w, "Multi-word tokens (e.g., \"fly rog\") should be supplied exactly as listed above.")
	}
}

func readPrompt(opts *cli.Config, stdin io.Reader) (string, error) {
	if opts.Subject != "" {
		if isPipedInput(stdin) {
			data, err := readStdinWithTimeout(stdin, stdinTimeoutDuration())
			if err != nil {
				return "", err
			}
			return trimTrailingNewlines(opts.Subject) + "\n" + trimTrailingNewlines(string(data)), nil
		}
		return trimTrailingNewlines(opts.Subject), nil
	}
	if opts.InputPath != "" {
		data, err := os.ReadFile(opts.InputPath)
		if err != nil {
			return "", err
		}
		return trimTrailingNewlines(string(data)), nil
	}
	if isPipedInput(stdin) {
		data, err := readStdinWithTimeout(stdin, stdinTimeoutDuration())
		if err != nil {
			return "", err
		}
		return trimTrailingNewlines(string(data)), nil
	}
	return "", nil
}

func trimTrailingNewlines(value string) string {
	return strings.TrimRight(value, "\r\n")
}

func isPipedInput(r io.Reader) bool {
	if file, ok := r.(*os.File); ok {
		info, err := file.Stat()
		if err == nil {
			return (info.Mode() & os.ModeCharDevice) == 0
		}
	}
	return false
}

func writeOutput(path string, data []byte, stdout io.Writer) error {
	if path == "" {
		_, err := stdout.Write(data)
		return err
	}
	return os.WriteFile(path, data, 0o644)
}

func emitError(err *CLIError, jsonMode bool, stdout, stderr io.Writer) {
	if jsonMode {
		payload, marshalErr := json.MarshalIndent(map[string]*CLIError{"error": err}, "", "  ")
		if marshalErr != nil {
			writeError(stderr, err.Message)
			return
		}
		payload = append(payload, '\n')
		if _, werr := stdout.Write(payload); werr != nil {
			writeError(stderr, werr.Error())
		}
		return
	}
	writeError(stderr, err.Message)
}

func writeError(w io.Writer, message string) {
	if message == "" {
		return
	}
	fmt.Fprintf(w, "error: %s\n", message)
}

// defaultHelpTokenBudget bounds the block text a single `bar help token` call
// emits, kept below the size at which Claude Code stores a tool result out of
// line (25,010 bytes arrived inline, 30,010 did not); pi cuts at 50KB.
const defaultHelpTokenBudget = 20480

// helpBatch describes a multi-operand help call whose blocks are emitted whole,
// in argument order, under a shared byte budget.
type helpBatch struct {
	noun   string // "token" or "composition"; names the rerun command
	names  []string
	skip   string
	budget int // zero selects defaultHelpTokenBudget
	render func(w io.Writer, name string) error
	label  bool // prefix each block with "# Composition: <name>"
}

// emitBudgetedHelpBatch emits blocks until the next one would push the emitted
// total past the budget; the first block is always emitted. The unprinted
// remainder is named on one closing line so the caller can request exactly
// those names next. An operand that fails to render is reported on stderr and
// makes the exit non-zero, but does not stop the remaining operands.
func emitBudgetedHelpBatch(stdout, stderr io.Writer, b helpBatch) int {
	budget := b.budget
	if budget == 0 {
		budget = defaultHelpTokenBudget
	}
	exit := 0
	emitted, total := 0, 0
	for i, operand := range b.names {
		name, part := splitHelpPartOperand(operand)
		var buf bytes.Buffer
		if err := b.render(&buf, name); err != nil {
			writeError(stderr, err.Error())
			exit = 1
			continue
		}
		title := strings.ToUpper(b.noun[:1]) + b.noun[1:]
		block := buf.String()
		confirmed := b.skip != "" && strings.Contains(block, b.skip)
		if confirmed {
			block = fmt.Sprintf("# %s: %s (confirmed: %q)\n", title, name, b.skip)
		} else if b.label {
			block = fmt.Sprintf("# %s: %s\n%s", title, name, block)
		}
		// A block larger than the budget is delivered in sequential parts; the end
		// line follows only the final part, so its presence marks a complete read.
		parts := []string{block}
		if budget-helpPartReserve >= helpPartMinimum {
			parts = splitHelpBlock(block, budget-helpPartReserve)
		}
		if part > len(parts) {
			writeError(stderr, fmt.Sprintf("%s %s has %d part(s), not %d", b.noun, name, len(parts), part))
			exit = 1
			continue
		}
		chunk := parts[part-1]
		if part > 1 {
			chunk = fmt.Sprintf("# %s: %s (part %d of %d)\n%s", title, name, part, len(parts), chunk)
		}
		final := part == len(parts)
		if final && !confirmed {
			if !strings.HasSuffix(chunk, "\n") {
				chunk += "\n"
			}
			chunk += fmt.Sprintf("\n— end %s: %s —\n", b.noun, name)
		}
		if emitted > 0 && total+len(chunk) > budget {
			writeHelpBatchRemainder(stdout, b.noun, b.names[i:])
			return exit
		}
		if emitted > 0 {
			fmt.Fprintln(stdout)
		}
		_, _ = io.WriteString(stdout, chunk)
		emitted++
		total += len(chunk)
		if !final {
			rest := append([]string{fmt.Sprintf("%s@%d", name, part+1)}, b.names[i+1:]...)
			writeHelpBatchRemainder(stdout, b.noun, rest)
			return exit
		}
	}
	return exit
}

// helpPartReserve leaves room within the budget for a part header and end line.
const helpPartReserve = 256

// helpPartMinimum is the smallest usable part; budgets that leave less room
// emit oversized blocks whole.
const helpPartMinimum = 1024

// splitHelpPartOperand parses "<name>@<n>" into the name and its 1-based part; a
// bare name selects part 1.
func splitHelpPartOperand(operand string) (string, int) {
	if at := strings.LastIndex(operand, "@"); at > 0 {
		if n, err := strconv.Atoi(operand[at+1:]); err == nil && n > 0 {
			return operand[:at], n
		}
	}
	return operand, 1
}

// splitHelpBlock cuts block into consecutive parts of at most limit bytes, at the
// last sentence or line boundary before the limit; the parts concatenate to block.
func splitHelpBlock(block string, limit int) []string {
	var parts []string
	for len(block) > limit {
		cut := strings.LastIndexAny(block[:limit], "\n")
		if s := strings.LastIndex(block[:limit], ". "); s+2 > cut {
			cut = s + 1
		}
		if cut <= 0 {
			cut = limit
		}
		cut++
		parts = append(parts, block[:cut])
		block = block[cut:]
	}
	return append(parts, block)
}

// writeHelpBatchRemainder closes a partial batch with one line naming the
// names that were not printed and the exact call that prints them.
func writeHelpBatchRemainder(w io.Writer, noun string, rest []string) {
	fmt.Fprintf(w, "\nRemaining (not loaded): %s; rerun: bar help %s %s\n",
		strings.Join(rest, ", "), noun, strings.Join(rest, " "))
}
