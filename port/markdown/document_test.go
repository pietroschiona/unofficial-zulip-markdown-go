// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Pietro Schiona

package markdown_test

import (
	"strings"
	"testing"

	"github.com/pietroschiona/unofficial-zulip-markdown-go/port/markdown"
)

// TestCRLFMatchesLF pins the Python behaviour the CLI has to reproduce: the
// upstream reads documents with universal newlines, so a CRLF file must give
// byte-identical output to its LF twin. Before this test the CLI split on
// "\n" only, the markers never matched, and a CRLF document with an unknown
// tab key exited 0 instead of 2.
func TestCRLFMatchesLF(t *testing.T) {
	lf := "intro\n\n{start_tabs}\n{tab|python}\nprint(1)\n{tab|js}\nconsole.log(1)\n{end_tabs}\n\noutro\n"
	crlf := strings.ReplaceAll(lf, "\n", "\r\n")
	lone := strings.ReplaceAll(lf, "\n", "\r")

	want, err := markdown.Run(markdown.Document([]byte(lf)))
	if err != nil {
		t.Fatalf("LF document must render: %v", err)
	}
	for name, raw := range map[string]string{"crlf": crlf, "cr": lone} {
		got, err := markdown.Run(markdown.Document([]byte(raw)))
		if err != nil {
			t.Fatalf("%s document must render exactly like LF: %v", name, err)
		}
		if strings.Join(got, "\n") != strings.Join(want, "\n") {
			t.Fatalf("%s output differs from LF output", name)
		}
	}
}

// TestCRLFStillFailsClosed keeps the "no silent fallback" promise across
// line endings: an unknown tab key is an error whichever newline the file uses.
func TestCRLFStillFailsClosed(t *testing.T) {
	doc := "intro\r\n\r\n{start_tabs}\r\n{tab|fortran}\r\nx\r\n{end_tabs}\r\n"
	if _, err := markdown.Run(markdown.Document([]byte(doc))); err == nil {
		t.Fatal("CRLF document with an unknown tab key must be an error")
	}
}
