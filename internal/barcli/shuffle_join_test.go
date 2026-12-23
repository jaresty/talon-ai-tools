package barcli

import (
	"reflect"
	"strings"
	"testing"
)

// P11: with Join=0 each seed draws exactly the tokens it drew before --join existed.
var shuffleGoldenBeforeJoin = []struct {
	seed  int64
	fill  float64
	token string
}{
	{1, 0.5, "to stream aligned team pull solo gist mu spike presenterm"},
	{2, 0.5, "fun_mode fix live good reset bog"},
	{3, 0.5, "plan relay descend lag slides slack"},
	{4, 0.5, "product_manager_to_team probe minimal dip rog"},
	{5, 0.5, "kindly make mirror percept commit diagram fog"},
	{6, 0.5, "peer_engineer_explanation sim solo yield browse"},
	{7, 0.5, "coach kindly sort audit minimal gauge automate"},
	{8, 0.5, "product_manager_to_team fix solo minimal amount chain adr fip ong"},
	{9, 0.5, "designer_to_pm sim mirror bog"},
	{10, 0.5, "inform as principal engineer gently sort relay skim dig"},
	{11, 0.5, "teach_junior_dev sim product timeline ledger"},
	{12, 0.5, "announce as teacher to programmer sim audit ration plain fip bog"},
	{13, 0.5, "executive_brief sort chain questions ong"},
	{14, 0.5, "as Buddha to analyst casually show gist scale crystal sketch"},
	{15, 0.5, "product_manager_to_team pull ration mean"},
	{16, 0.5, "to rubber duck casually check solo walkthrough browse"},
	{17, 0.5, "orient as scientist gently pull dialogue"},
	{18, 0.5, "product_manager_to_team diff audit seep dialogue"},
	{19, 0.5, "kindly make audit cause conjoin fip rog"},
	{20, 0.5, "designer_to_pm check storage guard"},
	{1, 0.9, "teach_junior_dev sim blind full struct boom reference sketch fly rog"},
	{2, 0.9, "fun_mode fix live good reset elicit adr fly rog"},
	{3, 0.9, "executive_brief probe witness mirror cost origin reel hunk fly ong"},
	{4, 0.9, "product_manager_to_team probe minimal fail walkthrough browse fly ong"},
	{5, 0.9, "product_manager_to_team fix relay skim scale wasinawa svg bog"},
	{6, 0.9, "peer_engineer_explanation sim solo mirror lag pulse variants store fip rog"},
	{7, 0.9, "coach to principal engineer kindly pick live skim afford compare wasinawa svg dip ong"},
	{8, 0.9, "product_manager_to_team fix solo minimal amount chain ibis fip ong"},
	{9, 0.9, "designer_to_pm sim relay zoom lacuna norm log html rog"},
	{10, 0.9, "designer_to_pm diff audit act cite timeline demo"},
	{11, 0.9, "teach_junior_dev sim live full calc taxonomy presenterm fig"},
	{12, 0.9, "peer_engineer_explanation probe live narrow argue questions svg fig"},
	{13, 0.9, "executive_brief sort live grow afford spur cocreate plain"},
	{14, 0.9, "product_manager_to_team pick audit fixpoint dam control tight jira fog"},
	{15, 0.9, "product_manager_to_team pull relay narrow jobs ibis adr fly rog"},
	{16, 0.9, "persuade as enthusiast to product manager kindly make zoom must pulse slides store fly ong"},
	{17, 0.9, "teach_junior_dev probe solo max motifs gate indirect sync fly ong"},
	{18, 0.9, "product_manager_to_team diff audit gist stable sense contextualise shellscript dip bog"},
	{19, 0.9, "designer_to_pm check gist relations depends problem skill fip rog"},
	{20, 0.9, "designer_to_pm check relay deep struct template diagram fly bog"},
}

func TestShuffleJoinZeroKeepsSeeds(t *testing.T) {
	g := loadCompletionGrammar(t)
	for _, c := range shuffleGoldenBeforeJoin {
		r, err := Shuffle(g, ShuffleOptions{Seed: c.seed, Fill: c.fill})
		if err != nil {
			t.Fatalf("seed %d: %v", c.seed, err)
		}
		if got := strings.Join(r.Tokens, " "); got != c.token {
			t.Fatalf("seed %d fill %v: tokens changed\nwant %q\ngot  %q", c.seed, c.fill, c.token, got)
		}
	}
}

// P12: with Join=1, the scope and method draws are each one a+b token of two distinct parts.
func TestShuffleJoinOneEmitsJoinedTokens(t *testing.T) {
	g := loadCompletionGrammar(t)
	for seed := int64(1); seed <= 20; seed++ {
		r, err := Shuffle(g, ShuffleOptions{Seed: seed, Fill: 0, Join: 1, Include: []string{"scope", "method"}})
		if err != nil {
			t.Fatalf("seed %d: %v", seed, err)
		}
		for axis, vals := range map[string][]string{"scope": r.Axes.Scope, "method": r.Axes.Method} {
			if len(vals) != 1 {
				t.Fatalf("seed %d: expected one %s token, got %v", seed, axis, vals)
			}
			parts := strings.Split(vals[0], "+")
			if len(parts) != 2 || parts[0] == parts[1] {
				t.Fatalf("seed %d: expected %s a+b with distinct parts, got %q", seed, axis, vals[0])
			}
		}
	}
}

// P13: the same seed and join rate reproduce the same tokens.
func TestShuffleJoinReproducible(t *testing.T) {
	g := loadCompletionGrammar(t)
	opts := ShuffleOptions{Seed: 7, Fill: 0.9, Join: 0.5}
	a, err := Shuffle(g, opts)
	if err != nil {
		t.Fatal(err)
	}
	b, err := Shuffle(g, opts)
	if err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(a.Tokens, b.Tokens) {
		t.Fatalf("expected identical tokens, got %v and %v", a.Tokens, b.Tokens)
	}
}

// P16: bar shuffle embeds definitions by default, like bar build; --fetch turns it off.
func TestShuffleEmbedsByDefault(t *testing.T) {
	t.Setenv(disableStateEnv, "1")
	embedded := runBuildCLI(t, []string{"shuffle", "--seed", "3", "--subject", "x"}, nil)
	if embedded.Exit != 0 || !strings.Contains(embedded.Stdout, sectionTokenDefinitions) {
		t.Fatalf("expected embedded definitions by default (exit %d), got:\n%s%s", embedded.Exit, embedded.Stdout, embedded.Stderr)
	}
	fetched := runBuildCLI(t, []string{"shuffle", "--seed", "3", "--subject", "x", "--fetch"}, nil)
	if fetched.Exit != 0 || strings.Contains(fetched.Stdout, sectionTokenDefinitions) {
		t.Fatalf("expected no embedded definitions with --fetch (exit %d), got:\n%s%s", fetched.Exit, fetched.Stdout, fetched.Stderr)
	}
}
