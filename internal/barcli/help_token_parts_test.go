package barcli

import (
	"regexp"
	"strings"
	"testing"
)

var partFooterRe = regexp.MustCompile(`rerun: bar help token (\S+)`)

// collectParts follows Remaining footers for a single oversized token and returns each call's stdout.
func collectParts(t *testing.T, name string) []string {
	t.Helper()
	var outs []string
	next := name
	for i := 0; next != "" && i < 20; i++ {
		out, errOut, exit := runHelpToken(t, next)
		if exit != 0 {
			t.Fatalf("bar help token %s: exit %d: %s", next, exit, errOut)
		}
		outs = append(outs, out)
		next = ""
		if m := partFooterRe.FindStringSubmatch(out); m != nil {
			next = m[1]
		}
	}
	return outs
}

// TestHelpTokenEndLineAfterFinalPart specifies property [1]: the end line appears once,
// after the definition's last text, only in the call that delivers its final part.
func TestHelpTokenEndLineAfterFinalPart(t *testing.T) {
	for _, name := range []string{"witness", "ground"} {
		outs := collectParts(t, name)
		end := "— end token: " + name + " —"
		for i, out := range outs {
			n := strings.Count(out, end)
			if i < len(outs)-1 && n != 0 {
				t.Fatalf("%s part %d: end line before final part", name, i+1)
			}
			if i == len(outs)-1 {
				body := strings.TrimRight(strings.Split(out, "\nRemaining")[0], "\n")
				if n != 1 || !strings.HasSuffix(body, end) {
					t.Fatalf("%s: final output must end its definition with %q", name, end)
				}
			}
		}
	}
}

// wantHelpTokenBudget keeps one call under the size at which Claude Code stores a
// tool result out of line (25,010 bytes arrived inline, 30,010 did not) and well
// under pi's 50KB cut.
const wantHelpTokenBudget = 20480

// TestHelpTokenGroundLoadsInFewCalls: a budget far below the harness limits only
// multiplies calls, and many identical calls invite a script that joins them.
func TestHelpTokenGroundLoadsInFewCalls(t *testing.T) {
	if n := len(collectParts(t, "ground")); n > 3 {
		t.Fatalf("ground takes %d help calls; want at most 3", n)
	}
}

// TestHelpTokenEveryCallWithinBudget specifies property [2].
func TestHelpTokenEveryCallWithinBudget(t *testing.T) {
	for _, out := range collectParts(t, "ground") {
		body := strings.Split(out, "\nRemaining (not loaded):")[0]
		if len(body) > wantHelpTokenBudget {
			t.Fatalf("call emitted %d bytes of block text, budget %d", len(body), wantHelpTokenBudget)
		}
	}
}

var partHeaderRe = regexp.MustCompile(`(?m)^# Token: ground \(part \d+ of \d+\)\n`)

// TestHelpTokenPartsReassembleExactly specifies property [3].
func TestHelpTokenPartsReassembleExactly(t *testing.T) {
	var whole strings.Builder
	if err := renderTokenHelpForTest(&whole, "ground"); err != nil {
		t.Fatal(err)
	}
	var got strings.Builder
	for _, out := range collectParts(t, "ground") {
		body := strings.Split(out, "\nRemaining (not loaded):")[0]
		body = partHeaderRe.ReplaceAllString(body, "")
		body = strings.Replace(body, "\n— end token: ground —\n", "", 1)
		got.WriteString(body)
	}
	if got.String() != whole.String() {
		t.Fatalf("reassembled parts differ from full definition (got %d bytes, want %d)", got.Len(), whole.Len())
	}
}

func renderTokenHelpForTest(w *strings.Builder, name string) error {
	grammar, err := LoadGrammar("")
	if err != nil {
		return err
	}
	return renderHelpToken(w, grammar, name)
}
