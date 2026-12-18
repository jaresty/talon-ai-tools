package cli

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

// axisFlags is the set of bar grammar axis names that map to axis:token syntax (not CLI flags).
var axisFlags = map[string]bool{
	"task": true, "topology": true, "completeness": true, "scope": true,
	"method": true, "form": true, "channel": true, "directional": true,
	"voice": true, "audience": true, "tone": true, "intent": true,
}

// Config represents the parsed CLI state consumed by the bar command entry points.
type Config struct {
	Command       string
	Tokens        []string
	Prompt        string
	Subject       string
	Addendum      string
	InputPath     string
	OutputPath    string
	JSON          bool
	GrammarPath   string
	Force         bool
	Help          bool
	Version       bool
	FixturePath   string
	FixtureWidth  int
	FixtureHeight int
	NoAltScreen   bool
	NoClipboard   bool
	EnvAllowlist  []string

	// Shuffle-specific flags
	Seed    int64
	Include []string
	Exclude []string
	Fill    float64
	Join    float64

	// SeedWords is the number of lateral-seed words injected by `bar build`
	// (0 = off, the default). Reuses Seed for reproducibility.
	SeedWords int

	// Mutate, when true, injects a mutation instruction into a `bar build`
	// prompt that perturbs one randomly-chosen active non-task token's stance.
	// Reuses Seed for reproducibility.
	Mutate bool

	// Embed, when true, makes `bar build` inline each active token's description
	// and each active composition's prose instead of emitting `bar help` fetch
	// hints (on by default; --fetch turns it off).
	Embed bool

	// Page selects one page of the paged embedded output (0 = not given). It
	// implies embedded mode. ID names a saved build for `--page N --id ID`.
	Page int
	ID   string
	// After is the continuation code printed in the Next: line of the page before the
	// requested one; pages after page 1 are served only with it.
	After string


	// install-skills specific flags
	Location string
	DryRun   bool

	// help llm specific flags
	Section string
	Compact bool

	// lookup specific flags (ADR-0163)
	Axis string

	// Skip holds a phrase passed via --skip; bar help token/composition uses it
	// to emit a one-line confirmation when the phrase matches the definition.
	Skip string

	// MaxBytes holds a budget passed via --max-bytes; bar help token stops at the
	// last whole block that fits. Zero means the flag was not given.
	MaxBytes int

	// Plain strips decorations (headers, bullets, descriptions) from token
	// listings, emitting one slug per line for piping to grep/fzf.
	Plain bool

	// NoInput prevents interactive prompting; TUI commands exit with guidance.
	NoInput bool

	// InitialCommand seeds the Run Command field in bar tui2 at launch time.
	InitialCommand string

	// Harness activates headless harness mode: reads JSON actions from stdin,
	// writes JSON state snapshots to stdout. No PTY required (ADR-0167).
	Harness bool
}

// Parse converts argv-like input into a Config.
func Parse(args []string) (*Config, error) {
	cfg := &Config{Fill: 0.5, Embed: true} // default fill probability; definitions embedded unless --fetch
	tokens := make([]string, 0, len(args))

	for i := 0; i < len(args); i++ {
		arg := args[i]
		switch {
		case arg == "--prompt", strings.HasPrefix(arg, "--prompt="):
			return nil, fmt.Errorf("--prompt flag has been removed.\n\nUse --subject to provide content for the LLM to act on,\nor --addendum to add clarification to the task.")
		case arg == "--subject":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--subject requires a value")
			}
			cfg.Subject = args[i]
		case strings.HasPrefix(arg, "--subject="):
			cfg.Subject = strings.TrimPrefix(arg, "--subject=")
		case arg == "--addendum":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--addendum requires a value")
			}
			cfg.Addendum = args[i]
		case strings.HasPrefix(arg, "--addendum="):
			cfg.Addendum = strings.TrimPrefix(arg, "--addendum=")
		case arg == "--input":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--input requires a path")
			}
			cfg.InputPath = args[i]
		case strings.HasPrefix(arg, "--input="):
			cfg.InputPath = strings.TrimPrefix(arg, "--input=")
		case arg == "--output" || arg == "-o":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("%s requires a path", arg)
			}
			cfg.OutputPath = args[i]
		case strings.HasPrefix(arg, "--output="):
			cfg.OutputPath = strings.TrimPrefix(arg, "--output=")
		case arg == "--json":
			cfg.JSON = true
		case arg == "--grammar":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--grammar requires a path")
			}
			cfg.GrammarPath = args[i]
		case strings.HasPrefix(arg, "--grammar="):
			cfg.GrammarPath = strings.TrimPrefix(arg, "--grammar=")
		case arg == "--fixture":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--fixture requires a path")
			}
			cfg.FixturePath = args[i]
		case strings.HasPrefix(arg, "--fixture="):
			cfg.FixturePath = strings.TrimPrefix(arg, "--fixture=")
		case arg == "--fixture-width":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--fixture-width requires a value")
			}
			width, err := strconv.Atoi(args[i])
			if err != nil || width <= 0 {
				return nil, fmt.Errorf("--fixture-width requires a positive integer")
			}
			cfg.FixtureWidth = width
		case strings.HasPrefix(arg, "--fixture-width="):
			value := strings.TrimPrefix(arg, "--fixture-width=")
			width, err := strconv.Atoi(value)
			if err != nil || width <= 0 {
				return nil, fmt.Errorf("--fixture-width requires a positive integer")
			}
			cfg.FixtureWidth = width
		case arg == "--width":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--width requires a value")
			}
			width, err := strconv.Atoi(args[i])
			if err != nil || width <= 0 {
				return nil, fmt.Errorf("--width requires a positive integer")
			}
			cfg.FixtureWidth = width
		case strings.HasPrefix(arg, "--width="):
			value := strings.TrimPrefix(arg, "--width=")
			width, err := strconv.Atoi(value)
			if err != nil || width <= 0 {
				return nil, fmt.Errorf("--width requires a positive integer")
			}
			cfg.FixtureWidth = width
		case arg == "--fixture-height":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--fixture-height requires a value")
			}
			height, err := strconv.Atoi(args[i])
			if err != nil || height <= 0 {
				return nil, fmt.Errorf("--fixture-height requires a positive integer")
			}
			cfg.FixtureHeight = height
		case strings.HasPrefix(arg, "--fixture-height="):
			value := strings.TrimPrefix(arg, "--fixture-height=")
			height, err := strconv.Atoi(value)
			if err != nil || height <= 0 {
				return nil, fmt.Errorf("--fixture-height requires a positive integer")
			}
			cfg.FixtureHeight = height
		case arg == "--height":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--height requires a value")
			}
			height, err := strconv.Atoi(args[i])
			if err != nil || height <= 0 {
				return nil, fmt.Errorf("--height requires a positive integer")
			}
			cfg.FixtureHeight = height
		case strings.HasPrefix(arg, "--height="):
			value := strings.TrimPrefix(arg, "--height=")
			height, err := strconv.Atoi(value)
			if err != nil || height <= 0 {
				return nil, fmt.Errorf("--height requires a positive integer")
			}
			cfg.FixtureHeight = height
		case arg == "--no-alt-screen":
			cfg.NoAltScreen = true
		case arg == "--no-clipboard":
			cfg.NoClipboard = true
		case arg == "--env":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--env requires a variable name")
			}
			name := strings.TrimSpace(args[i])
			if name == "" {
				return nil, fmt.Errorf("--env requires a non-empty variable name")
			}
			cfg.EnvAllowlist = appendEnvOnce(cfg.EnvAllowlist, name)
		case strings.HasPrefix(arg, "--env="):
			name := strings.TrimSpace(strings.TrimPrefix(arg, "--env="))
			if name == "" {
				return nil, fmt.Errorf("--env requires a non-empty variable name")
			}
			cfg.EnvAllowlist = appendEnvOnce(cfg.EnvAllowlist, name)
		case arg == "--force":
			cfg.Force = true
		case arg == "--help" || arg == "-h":
			cfg.Help = true
		case arg == "--version" || arg == "-v":
			cfg.Version = true
		case arg == "--location":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--location requires a path")
			}
			cfg.Location = args[i]
		case strings.HasPrefix(arg, "--location="):
			cfg.Location = strings.TrimPrefix(arg, "--location=")
		case arg == "--dry-run":
			cfg.DryRun = true
		case arg == "--seed":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--seed requires a value")
			}
			seed, err := strconv.ParseInt(args[i], 10, 64)
			if err != nil {
				return nil, fmt.Errorf("--seed requires an integer: %v", err)
			}
			cfg.Seed = seed
		case strings.HasPrefix(arg, "--seed="):
			value := strings.TrimPrefix(arg, "--seed=")
			seed, err := strconv.ParseInt(value, 10, 64)
			if err != nil {
				return nil, fmt.Errorf("--seed requires an integer: %v", err)
			}
			cfg.Seed = seed
		case arg == "--seed-words":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--seed-words requires a value")
			}
			n, err := strconv.Atoi(args[i])
			if err != nil {
				return nil, fmt.Errorf("--seed-words requires an integer: %v", err)
			}
			cfg.SeedWords = n
		case strings.HasPrefix(arg, "--seed-words="):
			value := strings.TrimPrefix(arg, "--seed-words=")
			n, err := strconv.Atoi(value)
			if err != nil {
				return nil, fmt.Errorf("--seed-words requires an integer: %v", err)
			}
			cfg.SeedWords = n
		case arg == "--mutate":
			cfg.Mutate = true
		case arg == "--embed":
			cfg.Embed = true
		case arg == "--fetch":
			cfg.Embed = false
		case arg == "--page":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--page requires a value")
			}
			n, err := strconv.Atoi(args[i])
			if err != nil || n < 1 {
				return nil, fmt.Errorf("--page requires a positive integer")
			}
			cfg.Page = n
		case arg == "--id":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--id requires a value")
			}
			cfg.ID = args[i]
		case arg == "--after":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--after requires a value")
			}
			cfg.After = args[i]
		case arg == "--include":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--include requires a value")
			}
			cfg.Include = parseCSV(args[i])
		case strings.HasPrefix(arg, "--include="):
			cfg.Include = parseCSV(strings.TrimPrefix(arg, "--include="))
		case arg == "--exclude":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--exclude requires a value")
			}
			cfg.Exclude = parseCSV(args[i])
		case strings.HasPrefix(arg, "--exclude="):
			cfg.Exclude = parseCSV(strings.TrimPrefix(arg, "--exclude="))
		case arg == "--fill":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--fill requires a value")
			}
			fill, err := strconv.ParseFloat(args[i], 64)
			if err != nil || fill < 0 || fill > 1 {
				return nil, fmt.Errorf("--fill requires a value between 0.0 and 1.0")
			}
			cfg.Fill = fill
		case strings.HasPrefix(arg, "--fill="):
			value := strings.TrimPrefix(arg, "--fill=")
			fill, err := strconv.ParseFloat(value, 64)
			if err != nil || fill < 0 || fill > 1 {
				return nil, fmt.Errorf("--fill requires a value between 0.0 and 1.0")
			}
			cfg.Fill = fill
		case arg == "--join":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--join requires a value")
			}
			join, err := strconv.ParseFloat(args[i], 64)
			if err != nil || join < 0 || join > 1 {
				return nil, fmt.Errorf("--join requires a value between 0.0 and 1.0")
			}
			cfg.Join = join
		case strings.HasPrefix(arg, "--join="):
			join, err := strconv.ParseFloat(strings.TrimPrefix(arg, "--join="), 64)
			if err != nil || join < 0 || join > 1 {
				return nil, fmt.Errorf("--join requires a value between 0.0 and 1.0")
			}
			cfg.Join = join
		case arg == "--section":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--section requires a section name")
			}
			cfg.Section = args[i]
		case strings.HasPrefix(arg, "--section="):
			cfg.Section = strings.TrimPrefix(arg, "--section=")
		case arg == "--skip":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--skip requires a value")
			}
			cfg.Skip = args[i]
		case strings.HasPrefix(arg, "--skip="):
			cfg.Skip = strings.TrimPrefix(arg, "--skip=")
		case arg == "--max-bytes":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("--max-bytes requires a value")
			}
			n, err := strconv.Atoi(args[i])
			if err != nil || n < 1 {
				return nil, fmt.Errorf("--max-bytes requires a positive integer")
			}
			cfg.MaxBytes = n
		case strings.HasPrefix(arg, "--max-bytes="):
			n, err := strconv.Atoi(strings.TrimPrefix(arg, "--max-bytes="))
			if err != nil || n < 1 {
				return nil, fmt.Errorf("--max-bytes requires a positive integer")
			}
			cfg.MaxBytes = n
		case arg == "--compact":
			cfg.Compact = true
		case arg == "--plain":
			cfg.Plain = true
		case arg == "--no-input":
			cfg.NoInput = true
		case arg == "--harness":
			cfg.Harness = true
		case arg == "--command", arg == "--cmd":
			i++
			if i >= len(args) {
				return nil, fmt.Errorf("%s requires a value", arg)
			}
			cfg.InitialCommand = args[i]
		case strings.HasPrefix(arg, "--command="):
			cfg.InitialCommand = strings.TrimPrefix(arg, "--command=")
		case strings.HasPrefix(arg, "--cmd="):
			cfg.InitialCommand = strings.TrimPrefix(arg, "--cmd=")
		case arg == "--axis":
			if i+1 >= len(args) {
				return nil, fmt.Errorf("--axis requires a value")
			}
			i++
			cfg.Axis = args[i]
		case strings.HasPrefix(arg, "--axis="):
			cfg.Axis = strings.TrimPrefix(arg, "--axis=")
		case strings.HasPrefix(arg, "--"):
			flagName := strings.TrimPrefix(arg, "--")
			if idx := strings.Index(flagName, "="); idx >= 0 {
				flagName = flagName[:idx]
			}
			if axisFlags[flagName] {
				return nil, fmt.Errorf("unknown flag %s\n  Did you mean: bar build %s:<token>\n  See valid tokens: bar help tokens %s", arg, flagName, flagName)
			}
			return nil, fmt.Errorf("unknown flag %s", arg)
		default:
			if cfg.Command == "" {
				cfg.Command = arg
			} else {
				tokens = append(tokens, arg)
			}
		}
	}

	if cfg.Command == "" && !cfg.Version {
		return nil, fmt.Errorf("usage: bar [build|shuffle|help|completion|preset|tui|tui2|install-skills|install-hooks]")
	}
	if cfg.Subject != "" && cfg.InputPath != "" {
		return nil, fmt.Errorf("--subject and --input cannot be used together")
	}

	cfg.Tokens = tokens
	return cfg, nil
}

// ResolveEnvValues returns environment variables allowed by the config and any that
// were requested but are missing from the current process environment.
func (cfg *Config) ResolveEnvValues() (map[string]string, []string) {
	envValues := make(map[string]string)
	missing := make([]string, 0, len(cfg.EnvAllowlist))
	for _, raw := range cfg.EnvAllowlist {
		name := strings.TrimSpace(raw)
		if name == "" {
			continue
		}
		if _, exists := envValues[name]; exists {
			continue
		}
		if value, ok := os.LookupEnv(name); ok {
			envValues[name] = value
		} else {
			missing = append(missing, name)
		}
	}
	return envValues, missing
}

func appendEnvOnce(list []string, name string) []string {
	for _, existing := range list {
		if existing == name {
			return list
		}
	}
	return append(list, name)
}

func parseCSV(value string) []string {
	parts := strings.Split(value, ",")
	result := make([]string, 0, len(parts))
	for _, part := range parts {
		trimmed := strings.TrimSpace(part)
		if trimmed != "" {
			result = append(result, trimmed)
		}
	}
	return result
}
