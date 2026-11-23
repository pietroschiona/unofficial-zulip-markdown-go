package markdown_test

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/pietroschiona/unofficial-zulip-markdown-go/markdown"
)

// TestFrozenCorpus compares the port with outputs produced by the upstream
// Zulip tabbed-sections preprocessor. Expected files are never regenerated
// here.
func TestFrozenCorpus(t *testing.T) {
	inputs, err := filepath.Glob("../../testdata/corpus/*.md")
	if err != nil {
		t.Fatal(err)
	}
	if len(inputs) == 0 {
		t.Fatal("no frozen cases")
	}
	for _, in := range inputs {
		name := filepath.Base(in)
		t.Run(name, func(t *testing.T) {
			raw, err := os.ReadFile(in)
			if err != nil {
				t.Fatal(err)
			}
			wantRaw, err := os.ReadFile(filepath.Join("../../testdata/expected", name[:len(name)-3]+".out"))
			if err != nil {
				t.Fatal(err)
			}
			lines := strings.Split(string(raw), "\n")
			got, err := markdown.Run(lines)
			if err != nil {
				t.Fatal(err)
			}
			if diff := strings.Join(got, "\n"); diff != string(wantRaw) {
				t.Fatalf("output mismatch\n--- got ---\n%s\n--- want ---\n%s", diff, wantRaw)
			}
		})
	}
}

func TestInvalidSections(t *testing.T) {
	cases := map[string]string{
		"missing end":     "{start_tabs}\n{tab|python}\nprint(1)\n",
		"missing start":   "{tab|python}\nprint(1)\n{end_tabs}\n",
		"unknown tab key": "{start_tabs}\n{tab|fortran}\nx\n{end_tabs}\n",
	}
	for name, doc := range cases {
		t.Run(name, func(t *testing.T) {
			if _, err := markdown.Run(strings.Split(doc, "\n")); err == nil {
				t.Fatal("expected an error")
			}
		})
	}
}
