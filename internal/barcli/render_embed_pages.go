package barcli

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"math"
	"strings"
)

const (
	// embedPageBudget is the byte budget of one page of embedded output, kept below
	// the size at which Claude Code stores a tool result out of line (25,010 bytes
	// arrived inline, 30,010 did not); pi cuts at 50KB. A single block larger than
	// the budget stays whole on a page of its own.
	embedPageBudget = 20000
	// embedDoneLine ends the last page.
	embedDoneLine = "All token definitions and composition rules are loaded."
	// embedFooterAllowance reserves room for a page footer when packing.
	embedFooterAllowance = 300
	// embedPartReserve leaves room within a page for headers, a part marker and a
	// footer, so a part cut to budget-embedPartReserve fits a page of its own.
	embedPartReserve = 1000

	embedDefinitionsContinued  = "=== TOKEN DEFINITIONS 定義 (continued) ==="
	embedCompositionsContinued = "=== COMPOSITION RULES 合成 (CO-PRESENCE) (continued) ==="
	embedCompositionsIntro     = "↓ [Additional rules that apply because specific token combinations are co-present. Applied on top of TOKENS.]"
	// embedPendingHeading opens page 1's list of what later pages hold, written where
	// those sections would otherwise be read.
	embedPendingHeading = "=== NOT YET LOADED (on later pages) ==="
)

// embedBlock is one indivisible unit of embedded output: a definition row (with
// its conflict note) or one composition's prose.
type embedBlock struct {
	label       string
	composition bool
	text        string
	cont        bool // a later part of a block split to fit the budget
}

// embedBlocks returns the definition rows then the composition prose, in render order.
func embedBlocks(result *BuildResult) []embedBlock {
	var blocks []embedBlock
	for _, c := range result.HydratedConstraints {
		axisKey := strings.ToLower(strings.TrimSpace(c.Axis))
		token := strings.TrimSpace(c.Token)
		if token == "" {
			continue
		}
		text := fmt.Sprintf("- %s (%s): %s\n", axisKey, token, strings.TrimSpace(c.Description))
		if c.ConflictNote != "" {
			text += fmt.Sprintf("  ↳ %s\n", c.ConflictNote)
		}
		blocks = append(blocks, embedBlock{label: token, text: text})
	}
	if len(result.HydratedPersona) > 0 {
		var pb strings.Builder
		writePersonaDefinitionRow(&pb, result.HydratedPersona)
		for _, line := range strings.Split(strings.TrimRight(pb.String(), "\n"), "\n") {
			label := line
			if i := strings.Index(line, ")"); i > 0 {
				label = strings.TrimPrefix(line[:i], "- ")
			}
			blocks = append(blocks, embedBlock{label: label, text: line + "\n"})
		}
	}
	for _, comp := range result.ActiveCompositions {
		if p := strings.TrimSpace(comp.Prose); p != "" {
			blocks = append(blocks, embedBlock{label: strings.TrimSpace(comp.Name), composition: true, text: p + "\n\n"})
		}
	}
	return blocks
}

// embedUnits splits every block larger than limit into parts with the same
// splitter `bar help token` uses (at the last sentence or line boundary within
// limit); the parts concatenate to the block. The first part keeps the block's
// label and later parts are labelled <label>@2, <label>@3, and so on.
func embedUnits(blocks []embedBlock, limit int) []embedBlock {
	var units []embedBlock
	for _, blk := range blocks {
		if limit < helpPartMinimum || len(blk.text) <= limit {
			units = append(units, blk)
			continue
		}
		for j, part := range splitHelpBlock(blk.text, limit) {
			u := blk
			u.text = part
			if j > 0 {
				u.label = fmt.Sprintf("%s@%d", blk.label, j+1)
				u.cont = true
			}
			units = append(units, u)
		}
	}
	return units
}

// paginateEmbedded renders the embedded output as pages. Page 1 carries the
// contract (REQUEST, AXES, TOKENS, FORMAT, META) followed by as many blocks as fit
// in the budget; later pages carry the remaining blocks. Every page but the last
// ends with a Remaining line and a Next command from next; the last page says
// everything is loaded. A nil next omits the command.
func paginateEmbedded(result *BuildResult, budget int, next func(page int, after string) string) []string {
	plain := *result
	plain.EmbedLoading = ""
	pages := paginateEmbeddedPages(&plain, budget, next)
	if len(pages) <= 1 {
		return pages
	}
	// Page 1 names the page count and lists what later pages hold; both change page
	// 1's size, so repack until the layout they describe is the layout produced.
	led := *result
	led.EmbedLoading = strings.ReplaceAll(result.EmbedLoading, "{done}", embedDoneLine)
	for i := 0; i < 8; i++ {
		count, pending := len(pages), embedPendingFrom(pages)
		led.EmbedPageCount, led.EmbedPending = count, pending
		pages = paginateEmbeddedPages(&led, budget, next)
		if len(pages) == count && strings.Join(embedPendingFrom(pages), "\n") == strings.Join(pending, "\n") {
			break
		}
	}
	return pages
}

// embedPendingFrom lists, for each block on pages 2..M, '<label> (page N)', read from
// the Remaining footers: a label leaves the list on the page that carries it.
func embedPendingFrom(pages []string) []string {
	remaining := func(page string) []string {
		i := strings.LastIndex(page, "Remaining (not loaded): ")
		if i < 0 {
			return nil
		}
		line := page[i+len("Remaining (not loaded): "):]
		if j := strings.Index(line, "\n"); j >= 0 {
			line = line[:j]
		}
		return strings.Split(line, ", ")
	}
	var out []string
	for n := 1; n < len(pages); n++ {
		later := map[string]bool{}
		for _, l := range remaining(pages[n]) {
			later[l] = true
		}
		for _, l := range remaining(pages[n-1]) {
			if !later[l] {
				out = append(out, fmt.Sprintf("%s (page %d)", l, n+1))
			}
		}
	}
	return out
}

// paginateEmbeddedPages packs the blocks into pages; the result's EmbedLoading, when
// set, is written into page 1's TOKENS section.
func paginateEmbeddedPages(result *BuildResult, budget int, next func(page int, after string) string) []string {
	salt := ""
	if next != nil {
		salt = embedBuildSalt(result)
	}
	var lead strings.Builder
	if result.EmbedPageCount > 1 {
		fmt.Fprintf(&lead, "This text is page 1 of %d; the definitions and rules on %s are part of the task: run the shell command on the `Next:` line at the end of this text before any other tool call.\n", result.EmbedPageCount, laterPages(result.EmbedPageCount))
	}
	writeLeadSections(&lead, result)
	if len(result.EmbedPending) > 0 {
		lead.WriteString(embedPendingHeading + "\n")
		for _, p := range result.EmbedPending {
			lead.WriteString("- " + p + "\n")
		}
		lead.WriteString("Load them by running the `Next:` line at the end of this text.\n\n")
	}
	writeTailSections(&lead, result)

	allowance := embedFooterAllowance
	if next != nil {
		allowance += len(next(99, "00000000"))
	}

	type page struct {
		text   strings.Builder
		blocks []embedBlock
	}
	pages := []*page{{}}
	pages[0].text.WriteString(lead.String())
	sawDefinitions, sawCompositions := false, false

	for _, blk := range embedUnits(embedBlocks(result), budget-embedPartReserve) {
		cur := pages[len(pages)-1]
		header := func(fresh bool) string {
			switch {
			case blk.composition && !sawCompositions:
				return sectionCompositionRules + "\n" + embedCompositionsIntro + "\n"
			case blk.composition && fresh:
				return embedCompositionsContinued + "\n"
			case !blk.composition && !sawDefinitions:
				return sectionTokenDefinitions + "\n"
			case !blk.composition && fresh:
				return embedDefinitionsContinued + "\n"
			}
			return ""
		}
		body := blk.text
		if blk.cont {
			body = "[" + blk.label + "]\n" + body
		}
		chunk := header(len(cur.blocks) == 0 && cur.text.Len() == 0) + body
		if len(cur.blocks) > 0 && cur.text.Len()+len(chunk)+allowance > budget {
			cur = &page{}
			pages = append(pages, cur)
			chunk = header(true) + body
		}
		cur.text.WriteString(chunk)
		cur.blocks = append(cur.blocks, blk)
		if blk.composition {
			sawCompositions = true
		} else {
			sawDefinitions = true
		}
	}

	out := make([]string, len(pages))
	for i, pg := range pages {
		var b strings.Builder
		if i > 0 {
			// A page's first line names it, so a result that lost the start of a page
			// lacks that page's line.
			fmt.Fprintf(&b, "--- Page %d of %d begins ---\n", i+1, len(pages))
		}
		b.WriteString(strings.TrimRight(pg.text.String(), "\n"))
		b.WriteString("\n")
		body := b.String()
		if i < len(pages)-1 {
			var labels []string
			for _, later := range pages[i+1:] {
				for _, blk := range later.blocks {
					labels = append(labels, blk.label)
				}
			}
			fmt.Fprintf(&b, "\n--- Page %d of %d. Remaining (not loaded): %s\n", i+1, len(pages), strings.Join(labels, ", "))
			if next != nil {
				fmt.Fprintf(&b, "Next: %s\n", next(i+2, continuationCode(salt, body)))
			}
		} else {
			fmt.Fprintf(&b, "\n--- Page %d of %d.\n%s\n", i+1, len(pages), embedDoneLine)
		}
		out[i] = b.String()
	}
	return out
}

// shellQuote single-quotes s for display in a Next command.
// embedBuildSalt identifies a build by its complete unpaged output (without the
// loading instruction, which is grammar text and the same for every build). Mixing it
// into the continuation codes makes the same page of two different builds print
// different codes, so a code cannot be known from another build.
func embedBuildSalt(result *BuildResult) string {
	plain := *result
	plain.EmbedLoading = ""
	plain.EmbedPageCount, plain.EmbedPending = 0, nil
	sum := sha256.Sum256([]byte(paginateEmbeddedPages(&plain, math.MaxInt32, nil)[0]))
	return hex.EncodeToString(sum[:])
}

// continuationCode is the code a page prints in its Next line: the first 8 hex
// characters of the SHA-256 of the build's salt and the page's text before its
// footer. The page after it is served only with this code, so a command composed
// before the page was read cannot fetch the page after it.
func continuationCode(salt, body string) string {
	sum := sha256.Sum256([]byte(salt + "\x00" + body))
	return hex.EncodeToString(sum[:])[:8]
}

// pageCode is continuationCode for a page as served (body plus footer).
func pageCode(salt, page string) string {
	if i := strings.LastIndex(page, "\n--- Page "); i >= 0 {
		page = page[:i]
	}
	return continuationCode(salt, page)
}

// checkContinuation allows page n of pages only when n is 1 or after is the code
// printed on page n-1. It refuses to serve a page that was not reached by reading the
// page before it, which also stops several pages being fetched by one command.
func checkContinuation(result *BuildResult, pages []string, n int, after string) error {
	if n <= 1 {
		return nil
	}
	if after == pageCode(embedBuildSalt(result), pages[n-2]) {
		return nil
	}
	return fmt.Errorf("page %d needs the continuation code printed in the Next: line at the end of page %d; run that Next: line exactly, one page per command", n, n-1)
}

func shellQuote(s string) string {
	return "'" + strings.ReplaceAll(s, "'", `'\''`) + "'"
}

// fullBuildCommand is the Next command that needs no saved state: the original
// build arguments plus --embed and the requested page.
func fullBuildCommand(tokens []string, addendum, subject string, page int, after string) string {
	parts := []string{programWord(), "build"}
	parts = append(parts, tokens...)
	if strings.TrimSpace(addendum) != "" {
		parts = append(parts, "--addendum", shellQuote(addendum))
	}
	if strings.TrimSpace(subject) != "" {
		parts = append(parts, "--subject", shellQuote(subject))
	}
	parts = append(parts, "--embed", "--page", fmt.Sprint(page))
	if after != "" {
		parts = append(parts, "--after", after)
	}
	return strings.Join(parts, " ")
}

// laterPages names pages 2..n.
func laterPages(n int) string {
	if n == 2 {
		return "page 2"
	}
	return fmt.Sprintf("pages 2 to %d", n)
}

// ProgramName is how Next lines name this program. It is "bar" unless the
// binary was invoked by path, in which case cmd/bar sets the absolute path so a
// continuation runs the same binary.
var ProgramName = "bar"

// programWord is ProgramName as one shell word: quoted only when it needs it.
func programWord() string {
	if strings.ContainsAny(ProgramName, " \t'\"$`\\") {
		return shellQuote(ProgramName)
	}
	return ProgramName
}
