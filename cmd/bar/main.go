package main

import (
	"os"
	"path/filepath"
	"strings"

	"github.com/jaresty/talon-ai-tools/internal/barcli"
)

// barVersion is set at build time via -ldflags "-X main.barVersion=x.y.z"
var barVersion = "dev"

func main() {
	// Pass version to barcli for update checks
	barcli.SetVersion(barVersion)
	// Run by path (not found on PATH): name that path in Next lines so a paged
	// build continues with the same binary.
	if strings.Contains(os.Args[0], "/") {
		if abs, err := filepath.Abs(os.Args[0]); err == nil {
			barcli.ProgramName = abs
		}
	}
	os.Exit(barcli.Run(os.Args[1:], os.Stdin, os.Stdout, os.Stderr))
}
