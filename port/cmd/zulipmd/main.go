// Command zulipmd reads a Markdown document (from a file argument or stdin),
// expands Zulip tabbed sections exactly like Zulip's preprocessor, and writes
// the resulting document to stdout.
//
// SPDX-FileCopyrightText: 2026 Pietro Schiona
// SPDX-License-Identifier: Apache-2.0
package main

import (
	"fmt"
	"io"
	"os"
	"strings"

	"github.com/pietroschiona/unofficial-zulip-markdown-go/markdown"
)

func main() {
	var (
		raw []byte
		err error
	)
	switch len(os.Args) {
	case 1:
		raw, err = io.ReadAll(os.Stdin)
	case 2:
		raw, err = os.ReadFile(os.Args[1])
	default:
		fmt.Fprintln(os.Stderr, "usage: zulipmd [document.md]")
		os.Exit(2)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	out, err := markdown.Run(strings.Split(string(raw), "\n"))
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	if _, err := io.WriteString(os.Stdout, strings.Join(out, "\n")); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
}
