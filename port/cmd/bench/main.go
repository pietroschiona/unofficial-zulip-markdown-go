// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Pietro Schiona

// Command bench measures the in-process cost of expanding every document in
// a corpus. It exists so the benchmark compares the preprocessor, not process
// startup: the loop is timed with time.Since and reported as loop_ns.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"time"

	"github.com/pietroschiona/unofficial-zulip-markdown-go/port/markdown"
)

func main() {
	if len(os.Args) != 3 {
		fmt.Fprintln(os.Stderr, "usage: bench <corpus-dir|document.md> <repeat>")
		os.Exit(2)
	}
	var repeat int
	if _, err := fmt.Sscanf(os.Args[2], "%d", &repeat); err != nil || repeat < 1 {
		fmt.Fprintln(os.Stderr, "repeat must be a positive integer")
		os.Exit(2)
	}

	files := []string{os.Args[1]}
	if info, err := os.Stat(os.Args[1]); err == nil && info.IsDir() {
		files, err = filepath.Glob(filepath.Join(os.Args[1], "*.md"))
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		sort.Strings(files)
		if len(files) == 0 {
			fmt.Fprintln(os.Stderr, "no corpus files")
			os.Exit(2)
		}
	}

	var docs [][]string
	for _, name := range files {
		raw, err := os.ReadFile(name)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		docs = append(docs, markdown.Document(raw))
	}
	if len(docs) == 0 {
		fmt.Fprintln(os.Stderr, "empty corpus")
		os.Exit(2)
	}

	checksum := 0
	start := time.Now()
	for round := 0; round < repeat; round++ {
		for _, doc := range docs {
			out, err := markdown.Run(doc)
			if err != nil {
				fmt.Fprintln(os.Stderr, err)
				os.Exit(2)
			}
			checksum += len(strings.Join(out, "\n"))
		}
	}
	elapsed := time.Since(start)

	payload := map[string]any{
		"impl":     "go-unofficial-zulip-markdown",
		"requests": len(docs),
		"repeat":   repeat,
		"loop_ns":  elapsed.Nanoseconds(),
		"checksum": checksum,
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetEscapeHTML(false)
	if err := enc.Encode(payload); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
}
