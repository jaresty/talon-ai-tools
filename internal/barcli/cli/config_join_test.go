package cli

import "testing"

// P14: --join parses in both forms and rejects values outside 0.0–1.0.
func TestParseJoinFlag(t *testing.T) {
	for _, args := range [][]string{{"shuffle", "--join", "0.25"}, {"shuffle", "--join=0.25"}} {
		cfg, err := Parse(args)
		if err != nil {
			t.Fatalf("%v: %v", args, err)
		}
		if cfg.Join != 0.25 {
			t.Fatalf("%v: expected Join=0.25, got %v", args, cfg.Join)
		}
	}
	for _, args := range [][]string{{"shuffle", "--join", "1.5"}, {"shuffle", "--join=-1"}, {"shuffle", "--join"}} {
		if _, err := Parse(args); err == nil {
			t.Fatalf("%v: expected an error", args)
		}
	}
}
