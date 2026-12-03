package barcli

import (
	"strings"
	"testing"
)

// [1] TestHelpLLMDocumentsEmbed: the surfaces of `bar help llm` that serve build-flag
// documentation (--section advanced and --compact) document the embedded mode: the
// --embed flag, the BAR_EMBED=1 environment selector, the --page continuation, the
// --after continuation code, and the rule to run one page per command.
func TestHelpLLMDocumentsEmbed(t *testing.T) {
	for _, args := range [][]string{{"help", "llm", "--section", "advanced"}, {"help", "llm", "--compact"}} {
		r := runBuildCLI(t, args, nil)
		if r.Exit != 0 {
			t.Fatalf("bar %s: exit %d (stderr: %s)", strings.Join(args, " "), r.Exit, r.Stderr)
		}
		for _, want := range []string{"--embed", "BAR_EMBED=1", "--page", "--after", "one page per command"} {
			if !strings.Contains(r.Stdout, want) {
				t.Errorf("bar %s must document %q", strings.Join(args, " "), want)
			}
		}
	}
}
