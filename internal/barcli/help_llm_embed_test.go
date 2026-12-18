package barcli

import (
	"strings"
	"testing"
)

// [1] TestHelpLLMDocumentsEmbed: the surfaces of `bar help llm` that serve build-flag
// documentation (--section advanced and --compact) document the embedded default: the
// --fetch opt-out, the --page continuation, the
// --after continuation code, and the rule to run one page per command.
func TestHelpLLMDocumentsEmbed(t *testing.T) {
	for _, args := range [][]string{{"help", "llm", "--section", "advanced"}, {"help", "llm", "--compact"}} {
		r := runBuildCLI(t, args, nil)
		if r.Exit != 0 {
			t.Fatalf("bar %s: exit %d (stderr: %s)", strings.Join(args, " "), r.Exit, r.Stderr)
		}
		for _, want := range []string{"--fetch", "--page", "--after", "one page per command"} {
			if !strings.Contains(r.Stdout, want) {
				t.Errorf("bar %s must document %q", strings.Join(args, " "), want)
			}
		}
	}
}
