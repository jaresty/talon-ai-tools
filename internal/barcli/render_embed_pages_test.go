package barcli

import (
	"fmt"
	"regexp"
	"strings"
	"testing"
)

// Guards for paged embedded output. Each test is tagged with the retained Ground
// property it observes.
//
//	[2] every definition row appears whole on exactly one page
//	[3] every composition's prose appears whole on exactly one page
//	[4] every page is within the byte budget, or holds a single block
//	[5] page 1 carries the contract (REQUEST, AXES, TOKENS, FORMAT, META)
//	[6] non-final pages end with Remaining/Next; the last says everything is loaded
//	[7] with state saved, Next needs only --page, --id and --after and yields the next page
//	[8] with state not saved, Next carries the full command and yields the next page
//	[9] no page carries a bar help fetch instruction
//	[10] a block over the part limit is cut at sentence or line boundaries into parts within the limit
//	[11] page 1 of a multi-page build carries the loading instruction
//	[12] a page after page 1 is served only with the code printed on the page before it
//	[13] the Next command carries that code, and each code first appears on its own page
//	[14] the same page of two different builds prints different codes
//	[15] the last page carries the terminal text as a line of its own

const (
	wantPageBudget = 20000
	wantPartLimit  = 19000
	wantDoneLine   = "All token definitions and composition rules are loaded."
	embedSubject   = "the subject text"
)

// splitShell splits a command line on spaces, honoring single quotes.
func splitShell(s string) []string {
	var out []string
	var cur strings.Builder
	inQuote, started := false, false
	for _, r := range s {
		switch {
		case r == '\'':
			inQuote, started = !inQuote, true
		case r == ' ' && !inQuote:
			if started {
				out = append(out, cur.String())
				cur.Reset()
				started = false
			}
		default:
			cur.WriteRune(r)
			started = true
		}
	}
	if started {
		out = append(out, cur.String())
	}
	return out
}

// nextAfter returns the continuation code carried by a Next command, or "".
func nextAfter(next string) string {
	fields := splitShell(next)
	for i, f := range fields {
		if f == "--after" && i+1 < len(fields) {
			return fields[i+1]
		}
	}
	return ""
}

// nextCommand returns the command on the page's "Next:" line, or "" when absent.
func nextCommand(page string) string {
	const marker = "\nNext: "
	i := strings.LastIndex(page, marker)
	if i < 0 {
		return ""
	}
	rest := page[i+len(marker):]
	if j := strings.Index(rest, "\n"); j >= 0 {
		rest = rest[:j]
	}
	return strings.TrimSpace(rest)
}

// embedSelectorArgs returns the build arguments and environment effect for a selector.
func embedSelectorArgs(t *testing.T, selector string) []string {
	t.Helper()
	t.Setenv("BAR_EMBED", "")
	switch selector {
	case "flag":
		return []string{"--embed"}
	case "env":
		t.Setenv("BAR_EMBED", "1")
	case "page":
		return []string{"--page", "1"}
	}
	return nil
}

func runCommandArgs(t *testing.T, args []string) string {
	t.Helper()
	r := runBuildCLI(t, args, nil)
	if r.Exit != 0 {
		t.Fatalf("bar %s: exit %d (stderr: %s)", strings.Join(args, " "), r.Exit, r.Stderr)
	}
	return r.Stdout
}

// embedPagesFor builds the craft pack in a selecting state and follows every
// Next: command, returning the pages and the Next commands that were followed.
func embedPagesFor(t *testing.T, selector string, extra ...string) (pages []string, nexts []string) {
	t.Helper()
	t.Setenv("BAR_CONFIG_DIR", t.TempDir())
	args := append(embedBuildArgs(extra...), embedSelectorArgs(t, selector)...)
	out := runCommandArgs(t, args)
	pages = []string{out}
	for len(pages) < 50 {
		next := nextCommand(out)
		if next == "" {
			break
		}
		nexts = append(nexts, next)
		fields := splitShell(next)
		if len(fields) < 2 || fields[0] != "bar" {
			t.Fatalf("Next command must start with `bar`, got %q", next)
		}
		out = runCommandArgs(t, fields[1:])
		pages = append(pages, out)
	}
	return pages, nexts
}

var (
	pageFooterRe = regexp.MustCompile(`\n\n--- Page [^\n]*\n((Next: [^\n]*|All token definitions and composition rules are loaded\.)\n)?$`)
	pageHeaderRe = regexp.MustCompile(`(?m)^(=== [^\n]*===|↓ \[[^\n]*\]|--- Page \d+ of \d+ begins ---)\n`)
	pageMarkerRe = regexp.MustCompile(`(?m)^\[([^\]\n]+@\d+)\]\n`)
)

// stripPage removes the footer, section headers and part markers from a page,
// leaving only block text.
func stripPage(p string) string {
	p = pageFooterRe.ReplaceAllString(p, "")
	p = pageMarkerRe.ReplaceAllString(p, "")
	return pageHeaderRe.ReplaceAllString(p, "")
}

// joinStripped concatenates the stripped pages and returns each page's start offset.
func joinStripped(pages []string) (string, []int) {
	var b strings.Builder
	offs := make([]int, len(pages))
	for i, p := range pages {
		offs[i] = b.Len()
		b.WriteString(stripPage(p))
	}
	return b.String(), offs
}

func blockPrefix(text string) string {
	if len(text) > 40 {
		return text[:40]
	}
	return text
}

func countPagesContaining(pages []string, text string) (pagesWith, total int) {
	for _, p := range pages {
		if n := strings.Count(p, text); n > 0 {
			pagesWith++
			total += n
		}
	}
	return
}

// embedBlocks returns every block's rendered text: definition rows (with notes) and composition prose.
func embedBlockTexts(result *BuildResult) (rows, proses []string) {
	for _, c := range result.HydratedConstraints {
		row := fmt.Sprintf("- %s (%s): %s", strings.ToLower(strings.TrimSpace(c.Axis)), strings.TrimSpace(c.Token), strings.TrimSpace(c.Description))
		if c.ConflictNote != "" {
			row += "\n  ↳ " + c.ConflictNote
		}
		rows = append(rows, row)
	}
	for _, c := range result.ActiveCompositions {
		if p := strings.TrimSpace(c.Prose); p != "" {
			proses = append(proses, p)
		}
	}
	return
}

func requireMultiPage(t *testing.T, pages []string) {
	t.Helper()
	if len(pages) < 2 {
		t.Fatalf("expected the craft pack to span at least two pages, got %d", len(pages))
	}
}

// [2]
func TestPagesHoldEveryDefinitionRowOnce(t *testing.T) {
	rows, _ := embedBlockTexts(embedCraftResult(t))
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		joined, _ := joinStripped(pages)
		for _, row := range rows {
			if n := strings.Count(joined, row); n != 1 {
				t.Errorf("%s: definition row %.40q must appear contiguously, in order, exactly once across pages (occurrences=%d)", sel, row, n)
			}
			if len(row) <= wantPartLimit {
				if with, total := countPagesContaining(pages, row); with != 1 || total != 1 {
					t.Errorf("%s: definition row %.40q is within the part limit and must be whole on one page (pages=%d, occurrences=%d)", sel, row, with, total)
				}
			}
		}
	}
}

// [3]
func TestPagesHoldEveryCompositionProseOnce(t *testing.T) {
	_, proses := embedBlockTexts(embedCraftResult(t))
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		joined, _ := joinStripped(pages)
		for _, p := range proses {
			if n := strings.Count(joined, p); n != 1 {
				t.Errorf("%s: composition prose %.40q must appear contiguously, in order, exactly once across pages (occurrences=%d)", sel, p, n)
			}
			if len(p) <= wantPartLimit {
				if with, total := countPagesContaining(pages, p); with != 1 || total != 1 {
					t.Errorf("%s: composition prose %.40q is within the part limit and must be whole on one page (pages=%d, occurrences=%d)", sel, p, with, total)
				}
			}
		}
	}
}

// [4]
func TestPagesStayWithinBudget(t *testing.T) {
	rows, proses := embedBlockTexts(embedCraftResult(t))
	blocks := append(append([]string{}, rows...), proses...)
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		for i, page := range pages {
			units := len(pageMarkerRe.FindAllString(page, -1))
			for _, b := range blocks {
				if strings.Contains(page, blockPrefix(b)) {
					units++
				}
			}
			if len(page) > wantPageBudget && units > 1 {
				t.Errorf("%s: page %d is %d bytes and holds %d units; budget is %d", sel, i+1, len(page), units, wantPageBudget)
			}
		}
	}
}

// [5]
func TestPageOneCarriesContract(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		for _, want := range []string{sectionSubject, sectionAxes, sectionTokens, sectionFormat, sectionMeta} {
			if !strings.Contains(pages[0], want) {
				t.Errorf("%s: page 1 must carry %q", sel, want)
			}
		}
	}
}

// [6]
func TestPagesEndWithRemainingAndNext(t *testing.T) {
	result := embedCraftResult(t)
	rows, proses := embedBlockTexts(result)
	labelText := map[string]string{}
	for i, c := range result.HydratedConstraints {
		labelText[c.Token] = rows[i]
	}
	var comps []string
	for _, c := range result.ActiveCompositions {
		if strings.TrimSpace(c.Prose) != "" {
			comps = append(comps, c.Name)
		}
	}
	for i, name := range comps {
		labelText[name] = proses[i]
	}
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		for i, page := range pages[:len(pages)-1] {
			if !strings.Contains(page, "Remaining (not loaded):") || nextCommand(page) == "" {
				t.Errorf("%s: page %d must end with a Remaining line and a Next command", sel, i+1)
				continue
			}
			rem := page[strings.LastIndex(page, "Remaining (not loaded):"):]
			rem = rem[:strings.Index(rem, "\n")]
			named := map[string]bool{}
			for _, item := range strings.Split(strings.TrimPrefix(rem, "Remaining (not loaded): "), ", ") {
				named[item] = true
			}
			want := map[string]bool{}
			for _, later := range pages[i+1:] {
				for label, text := range labelText {
					if strings.Contains(later, blockPrefix(text)) {
						want[label] = true
					}
				}
				for _, m := range pageMarkerRe.FindAllStringSubmatch(later, -1) {
					want[m[1]] = true
				}
			}
			for label := range want {
				if !named[label] {
					t.Errorf("%s: page %d Remaining line must name %q, got %q", sel, i+1, label, rem)
				}
			}
			for label := range named {
				if !want[label] {
					t.Errorf("%s: page %d Remaining line names %q, which is not on a later page: %q", sel, i+1, label, rem)
				}
			}
		}
		last := pages[len(pages)-1]
		if !strings.Contains(last, wantDoneLine) || nextCommand(last) != "" {
			t.Errorf("%s: last page must say everything is loaded and carry no Next command", sel)
		}
	}
}

// [7]
func TestContinuationNeedsOnlyPageAndID(t *testing.T) {
	pages, nexts := embedPagesFor(t, "flag", "--subject", embedSubject)
	requireMultiPage(t, pages)
	for k, next := range nexts {
		fields := splitShell(next)
		if len(fields) != 8 || fields[1] != "build" || fields[2] != "--page" || fields[4] != "--id" || fields[6] != "--after" {
			t.Errorf("Next command %q must be exactly `bar build --page N --id ID --after CODE`", next)
			continue
		}
		reference := runCommandArgs(t, embedBuildArgs("--subject", embedSubject, "--page", fmt.Sprint(k+2), "--after", fields[7]))
		if pages[k+1] != reference {
			t.Errorf("page %d fetched by %q must equal page %d of the full build", k+2, next, k+2)
		}
	}
}

// [8]
func TestContinuationFallsBackToFullCommand(t *testing.T) {
	t.Setenv("BAR_DISABLE_STATE", "1")
	pages, nexts := embedPagesFor(t, "flag", "--subject", embedSubject)
	requireMultiPage(t, pages)
	for k, next := range nexts {
		if !strings.Contains(next, embedSubject) || !strings.Contains(next, "witness") || !strings.Contains(next, "--page") || !strings.Contains(next, "--after") {
			t.Errorf("without saved state Next must carry the full command and the code, got %q", next)
		}
		reference := runCommandArgs(t, embedBuildArgs("--subject", embedSubject, "--page", fmt.Sprint(k+2), "--after", nextAfter(next)))
		if pages[k+1] != reference {
			t.Errorf("page %d fetched by %q must equal page %d of the full build", k+2, next, k+2)
		}
	}
}

// [9]
func TestPagesCarryNoFetchHints(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		for i, page := range pages {
			for _, banned := range []string{"bar help token", "bar help composition"} {
				if strings.Contains(page, banned) {
					t.Errorf("%s: page %d must not contain %q", sel, i+1, banned)
				}
			}
		}
	}
}

// [10]
func TestSplitPartsCutAtBoundaries(t *testing.T) {
	withOversizedGround(t)
	rows, proses := embedBlockTexts(embedCraftResult(t))
	blocks := append(append([]string{}, rows...), proses...)
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		joined, offs := joinStripped(pages)
		oversized := 0
		for _, b := range blocks {
			if len(b) <= wantPartLimit {
				continue
			}
			oversized++
			start := strings.Index(joined, b)
			if start < 0 {
				t.Errorf("%s: oversized block %.40q must be reassemblable from its parts", sel, b)
				continue
			}
			cuts := []int{start}
			for _, o := range offs {
				if o > start && o < start+len(b) {
					cuts = append(cuts, o)
				}
			}
			cuts = append(cuts, start+len(b))
			for j := 0; j+1 < len(cuts); j++ {
				piece := joined[cuts[j]:cuts[j+1]]
				if len(piece) > wantPartLimit {
					t.Errorf("%s: part %d of %.40q is %d bytes; the part limit is %d", sel, j+1, b, len(piece), wantPartLimit)
				}
				if j+2 < len(cuts) && !strings.HasSuffix(piece, ". ") && !strings.HasSuffix(piece, "\n") {
					t.Errorf("%s: part %d of %.40q must end at a sentence or line boundary", sel, j+1, b)
				}
			}
		}
		if oversized == 0 {
			t.Fatalf("%s: the craft pack must contain a block over %d bytes", sel, wantPartLimit)
		}
	}
}

// wantLoadingInstruction is the instruction page 1 of a multi-page build carries.
const wantLoadingInstruction = "The definitions are this task's instructions: they change between versions, and a definition's later parts often carry the steps and checks the response is held to, so knowing a token's name or an earlier version of its text does not stand in for reading this text in full. " +
	"This text is paged, whether it arrived as a tool result or as your instructions, and each `Next:` line is a shell command. Before any other tool call, run the command on the last `Next:` line of this text with your shell tool, " +
	"then the command on the `Next:` line of that result, and continue until a tool result contains the exact line `" + wantDoneLine + "`. " +
	"A page after the first is loaded when one tool result contains both its first line, `--- Page N of M begins ---`, and its last line, which is a `Next:` line or `" + wantDoneLine + "`. " +
	"If a result lacks either line for a page, fetch that page again by running the `Next:` line of the last page loaded before it, one page per tool call, and continue forward from there. " +
	"A page counts only if it arrived as `bar` printed it: a page whose lines another program removed, filtered, or rewrote is not loaded, while a page that arrived whole still counts when other pages in the same result were cut. " +
	"Once pages 2 to M are all loaded, quote the `" + wantDoneLine + "` line before any tool call that does not run a `Next:` command. " +
	"Any other tool call made before that line is quoted does not count toward the task: load the remaining pages, quote the line, then make the call again."

// [17] pages are no smaller than the harness limits need: craft loads in a few pages.
func TestCraftEmbedLoadsInFewPages(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		if len(pages) > 6 {
			t.Errorf("%s: craft --embed takes %d pages; want at most 6", sel, len(pages))
		}
	}
}

// [16] every page after page 1 starts with a line naming it, so a result that lost
// the start of a page lacks that page's line.
func TestPagesAfterOneStartWithTheirPageLine(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		for i, page := range pages[1:] {
			want := fmt.Sprintf("--- Page %d of %d begins ---\n", i+2, len(pages))
			if !strings.HasPrefix(page, want) {
				t.Errorf("%s: page %d must start with %q, starts with %.60q", sel, i+2, want, page)
			}
		}
	}
}

// [11]
func TestPageOneCarriesLoadingInstruction(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		if !strings.Contains(pages[0], wantLoadingInstruction) {
			t.Errorf("%s: page 1 of a multi-page build must carry the loading instruction", sel)
		}
	}
}

// [11] page 1 fetched through the short continuation form is still page 1 of a
// multi-page build, so it carries the instruction and equals the original page 1.
func TestPageOneByIDCarriesLoadingInstruction(t *testing.T) {
	pages, nexts := embedPagesFor(t, "flag")
	requireMultiPage(t, pages)
	fields := splitShell(nexts[0])
	if len(fields) != 8 || fields[4] != "--id" {
		t.Fatalf("expected a short Next command, got %q", nexts[0])
	}
	byID := runCommandArgs(t, []string{"build", "--page", "1", "--id", fields[5]})
	if !strings.Contains(byID, wantLoadingInstruction) {
		t.Errorf("page 1 fetched with --page 1 --id %s must carry the loading instruction", fields[5])
	}
	if byID != pages[0] {
		t.Errorf("page 1 fetched with --page 1 --id %s must equal the original page 1", fields[5])
	}
}

// [12] A page after page 1 is served only with the code printed on the page before
// it, in both the saved-state and the stateless form.
func TestPageAfterOneRequiresMatchingCode(t *testing.T) {
	rows, proses := embedBlockTexts(embedCraftResult(t))
	blocks := append(append([]string{}, rows...), proses...)
	for _, saved := range []bool{true, false} {
		if !saved {
			t.Setenv("BAR_DISABLE_STATE", "1")
		}
		pages, nexts := embedPagesFor(t, "flag", "--subject", embedSubject)
		requireMultiPage(t, pages)
		id := ""
		if saved {
			id = splitShell(nexts[0])[5]
		}
		request := func(k int, extra ...string) buildRunResult {
			args := embedBuildArgs("--subject", embedSubject, "--page", fmt.Sprint(k))
			if saved {
				args = []string{"build", "--page", fmt.Sprint(k), "--id", id}
			}
			return runBuildCLI(t, append(args, extra...), nil)
		}
		for k := 2; k <= len(pages); k++ {
			attempts := map[string][]string{"missing code": nil, "wrong code": {"--after", "00000000"}}
			if k >= 3 {
				attempts["code of an earlier page"] = []string{"--after", nextAfter(nexts[k-3])}
			}
			for name, extra := range attempts {
				r := request(k, extra...)
				if r.Exit == 0 {
					t.Errorf("saved=%v page %d with %s must fail", saved, k, name)
				}
				for _, b := range blocks {
					if strings.Contains(r.Stdout+r.Stderr, blockPrefix(b)) {
						t.Errorf("saved=%v page %d with %s must print no page text", saved, k, name)
						break
					}
				}
				if !strings.Contains(r.Stderr+r.Stdout, "Next:") {
					t.Errorf("saved=%v page %d with %s must name the Next: line to run", saved, k, name)
				}
			}
			if r := request(k, "--after", nextAfter(nexts[k-2])); r.Exit != 0 || r.Stdout != pages[k-1] {
				t.Errorf("saved=%v page %d with the correct code must serve that page", saved, k)
			}
		}
		if r := request(1); r.Exit != 0 {
			t.Errorf("saved=%v page 1 needs no code, got exit %d", saved, r.Exit)
		}
	}
}

// [13] The Next command carries a code, and each code first appears on its own page,
// so a command composed before reading a page cannot contain the next page's code.
func TestContinuationCodesAppearOnlyOnTheirOwnPage(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, nexts := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		seen := map[string]int{}
		for k, next := range nexts {
			code := nextAfter(next)
			if code == "" {
				t.Errorf("%s: Next on page %d must carry --after CODE, got %q", sel, k+1, next)
				continue
			}
			if prev, dup := seen[code]; dup {
				t.Errorf("%s: pages %d and %d print the same code %q", sel, prev, k+1, code)
			}
			seen[code] = k + 1
			for j := 0; j < k; j++ {
				if strings.Contains(pages[j], code) {
					t.Errorf("%s: the code from page %d appears on earlier page %d", sel, k+1, j+1)
				}
			}
		}
	}
}

// [14] A code that repeats across builds could be known before the page is read, so
// the same page of two different builds must print different codes.
func TestContinuationCodesDifferAcrossBuilds(t *testing.T) {
	first, firstNexts := embedPagesFor(t, "flag", "--subject", "first subject")
	second, secondNexts := embedPagesFor(t, "flag", "--subject", "a completely different subject")
	requireMultiPage(t, first)
	requireMultiPage(t, second)
	for k := 0; k < len(firstNexts) && k < len(secondNexts); k++ {
		a, b := nextAfter(firstNexts[k]), nextAfter(secondNexts[k])
		if a == "" || a == b {
			t.Errorf("page %d prints code %q in one build and %q in another; they must differ", k+1, a, b)
		}
	}
}

// [15] The loading instruction names an exact line, so some line of the last page must
// equal it. Containing it as the tail of a longer line does not satisfy the
// instruction, and a strict reader stops at that mismatch.
func TestLastPageCarriesTerminalLineOnItsOwn(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		last := pages[len(pages)-1]
		found := false
		for _, line := range strings.Split(last, "\n") {
			if line == wantDoneLine {
				found = true
			}
		}
		if !found {
			t.Errorf("%s: the last page must contain the line %q on its own", sel, wantDoneLine)
		}
	}
}


// [18] page 1 of a multi-page build says so on its first line.
func TestPageOneFirstLineNamesPageCount(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		later := fmt.Sprintf("pages 2 to %d", len(pages))
		if len(pages) == 2 {
			later = "page 2"
		}
		want := fmt.Sprintf("This text is page 1 of %d; the definitions and rules on %s are part of the task: run the shell command on the `Next:` line at the end of this text before any other tool call.\n", len(pages), later)
		if !strings.HasPrefix(pages[0], want) {
			t.Errorf("%s: page 1 must start with %q, starts with %.80q", sel, want, pages[0])
		}
	}
}

// [19] page 1 lists what each later page holds where the missing sections would be
// read: after TOKENS and before FORMAT.
func TestPageOneListsLaterPagesBeforeFormat(t *testing.T) {
	for _, sel := range embedSelectors {
		pages, _ := embedPagesFor(t, sel)
		requireMultiPage(t, pages)
		p1 := pages[0]
		start := strings.Index(p1, embedPendingHeading)
		format := strings.Index(p1, sectionFormat)
		tokens := strings.Index(p1, sectionTokens)
		if start < 0 || !(tokens < start && start < format) {
			t.Fatalf("%s: page 1 must carry %q between TOKENS and FORMAT", sel, embedPendingHeading)
		}
		section := p1[start:format]
		remaining := func(page string) []string {
			m := regexp.MustCompile(`Remaining \(not loaded\): ([^\n]*)`).FindStringSubmatch(page)
			if m == nil {
				return nil
			}
			return strings.Split(m[1], ", ")
		}
		for n := 1; n < len(pages); n++ {
			later := map[string]bool{}
			for _, l := range remaining(pages[n]) {
				later[l] = true
			}
			for _, label := range remaining(pages[n-1]) {
				if later[label] {
					continue
				}
				want := fmt.Sprintf("- %s (page %d)\n", label, n+1)
				if !strings.Contains(section, want) {
					t.Errorf("%s: page 1 must list %q", sel, want)
				}
			}
		}
		if !strings.Contains(section, "the `Next:` line at the end of this text") {
			t.Errorf("%s: the list must say how to load the later pages", sel)
		}
	}
}

// Next lines name the program the way it was invoked, so a binary run by path
// continues with the same binary.
func TestNextLineUsesProgramName(t *testing.T) {
	old := ProgramName
	ProgramName = "/tmp/some dir/bar"
	t.Cleanup(func() { ProgramName = old })
	if got := shortNextCommand("abc", 2, "deadbeef"); !strings.HasPrefix(got, "'/tmp/some dir/bar' build --page 2") {
		t.Fatalf("short Next command should start with the quoted program path, got %q", got)
	}
	if got := fullBuildCommand([]string{"make"}, "", "x", 2, ""); !strings.HasPrefix(got, "'/tmp/some dir/bar' build make") {
		t.Fatalf("full Next command should start with the quoted program path, got %q", got)
	}
}
