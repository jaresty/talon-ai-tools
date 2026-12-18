package barcli

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"

	"github.com/jaresty/talon-ai-tools/internal/barcli/cli"
)

const (
	embedStateVersion = 1
	embedStatePrefix  = "embed-"
	embedStateMaxAge  = 24 * time.Hour
)

var embedIDPattern = regexp.MustCompile(`^[0-9a-f]{6,64}$`)

type storedEmbed struct {
	Version int         `json:"version"`
	SavedAt time.Time   `json:"saved_at"`
	Result  BuildResult `json:"result"`
	// EmbedLoading is kept beside the result because BuildResult does not serialize it;
	// a continuation must paginate with the same page-1 text as the original build.
	EmbedLoading string `json:"embed_loading,omitempty"`
}

// embedBuildID names a build by the content of its embedded output, so the same
// build always gets the same id and different builds cannot collide.
func embedBuildID(result *BuildResult) string {
	sum := sha256.Sum256([]byte(RenderPlainText(result)))
	return hex.EncodeToString(sum[:])[:10]
}

func embedStatePath(id string) (string, error) {
	root, err := resolveConfigRoot()
	if err != nil {
		return "", err
	}
	return filepath.Join(root, stateDirName, embedStatePrefix+id+".json"), nil
}

// saveEmbedBuild stores the build under id so later pages need only --page and
// --id. It returns errStateDisabled when state persistence is off. Entries older
// than embedStateMaxAge are pruned on each save.
func saveEmbedBuild(id string, result *BuildResult) error {
	if !shouldPersistState() {
		return errStateDisabled
	}
	path, err := embedStatePath(id)
	if err != nil {
		return err
	}
	payload, err := json.Marshal(storedEmbed{Version: embedStateVersion, SavedAt: time.Now().UTC(), Result: *result, EmbedLoading: result.EmbedLoading})
	if err != nil {
		return fmt.Errorf("marshal embedded build: %w", err)
	}
	if err := atomicWriteFile(path, append(payload, '\n'), 0o600); err != nil {
		return fmt.Errorf("write embedded build: %w", err)
	}
	pruneEmbedState(filepath.Dir(path))
	return nil
}

func pruneEmbedState(dir string) {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return
	}
	for _, e := range entries {
		name := e.Name()
		if !strings.HasPrefix(name, embedStatePrefix) || !strings.HasSuffix(name, ".json") {
			continue
		}
		if info, err := e.Info(); err == nil && time.Since(info.ModTime()) > embedStateMaxAge {
			_ = os.Remove(filepath.Join(dir, name))
		}
	}
}

func loadEmbedBuild(id string) (*BuildResult, error) {
	if !embedIDPattern.MatchString(id) {
		return nil, fmt.Errorf("--id %q is not a build id", id)
	}
	path, err := embedStatePath(id)
	if err != nil {
		return nil, err
	}
	data, err := os.ReadFile(path)
	if err != nil {
		if errors.Is(err, fs.ErrNotExist) {
			return nil, fmt.Errorf("no saved build for --id %s; rerun the original bar build command with --embed --page N", id)
		}
		return nil, fmt.Errorf("read saved build: %w", err)
	}
	var stored storedEmbed
	if err := json.Unmarshal(data, &stored); err != nil || stored.Version != embedStateVersion {
		return nil, fmt.Errorf("saved build for --id %s is unreadable; rerun the original bar build command with --embed --page N", id)
	}
	stored.Result.EmbedDefinitions = true
	stored.Result.EmbedLoading = stored.EmbedLoading
	return &stored.Result, nil
}

// shortNextCommand is the continuation command for a saved build.
func shortNextCommand(id string, page int, after string) string {
	if after == "" {
		return fmt.Sprintf("%s build --page %d --id %s", programWord(), page, id)
	}
	return fmt.Sprintf("%s build --page %d --id %s --after %s", programWord(), page, id, after)
}

// runEmbedContinuation serves `bar build --page N --id ID`: it renders page N of a
// saved build without tokens, subject or addendum.
func runEmbedContinuation(options *cli.Config, stdout, stderr io.Writer) int {
	result, err := loadEmbedBuild(options.ID)
	if err != nil {
		emitError(&CLIError{Type: "usage", Message: err.Error()}, options.JSON, stdout, stderr)
		return 1
	}
	pages := paginateEmbedded(result, embedPageBudget, func(page int, after string) string { return shortNextCommand(options.ID, page, after) })
	if options.Page > len(pages) {
		emitError(&CLIError{Type: "usage", Message: fmt.Sprintf("--page %d is out of range: this build has %d pages", options.Page, len(pages))}, options.JSON, stdout, stderr)
		return 1
	}
	if err := checkContinuation(result, pages, options.Page, options.After); err != nil {
		emitError(&CLIError{Type: "usage", Message: err.Error()}, options.JSON, stdout, stderr)
		return 1
	}
	if err := writeOutput(options.OutputPath, []byte(pages[options.Page-1]), stdout); err != nil {
		emitError(&CLIError{Type: "io", Message: err.Error()}, options.JSON, stdout, stderr)
		return 1
	}
	return 0
}
