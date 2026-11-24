// Package markdown is an independent Go port of Zulip's tabbed-sections
// Markdown preprocessor (zerver/lib/markdown/tabbed_sections.py).
//
// SPDX-FileCopyrightText: 2026 Pietro Schiona
// SPDX-License-Identifier: Apache-2.0
package markdown

import (
	"errors"
	"regexp"
	"strings"
)

var (
	startSectionRe = regexp.MustCompile(`^\{start_tabs\}$`)
	endSectionRe   = regexp.MustCompile(`^\{end_tabs\}$`)
	tabContentRe   = regexp.MustCompile(`^\{tab\|([^}]+)\}$`)
)

// labels mirrors TAB_SECTION_LABELS upstream, including the keys that are the
// only ones accepted in a {tab|...} line.
var labels = map[string]string{
	"desktop-web":                    "Desktop/Web",
	"ios":                            "iOS",
	"android":                        "Android",
	"python":                         "Python",
	"js":                             "JavaScript",
	"curl":                           "curl",
	"zulip-send":                     "zulip-send",
	"instructions-for-all-platforms": "Instructions for all platforms",
	"for-a-bot":                      "For a bot",
	"for-yourself":                   "For yourself",
	"grafana-latest":                 "Grafana 8.3+",
	"grafana-older-version":          "Grafana 8.2 and below",
	"send-channel-message":           "Send a channel message",
	"send-dm":                        "Send a DM",
}

type tab struct {
	start int
	key   string
}

type section struct {
	found    bool
	hasStart bool
	start    int
	end      int
	hasEnd   bool
	tabs     []tab
}

// parseTabs mirrors upstream parse_tabs: the last {start_tabs} wins, every
// {tab|...} is collected in order, and the first {end_tabs} stops the scan.
func parseTabs(lines []string) section {
	var s section
	for i, line := range lines {
		if startSectionRe.MatchString(line) {
			s.start = i
			s.hasStart = true
			s.found = true
		}
		if m := tabContentRe.FindStringSubmatch(line); m != nil {
			s.tabs = append(s.tabs, tab{start: i, key: m[1]})
			s.found = true
		}
		if endSectionRe.MatchString(line) {
			s.end = i
			s.hasEnd = true
			s.found = true
			break
		}
	}
	return s
}

// Run replaces every tabbed section in lines with the HTML block upstream
// produces. It returns the document lines, or an error for documents the
// upstream code cannot render either (missing markers, unknown tab keys).
func Run(lines []string) ([]string, error) {
	s := parseTabs(lines)
	for s.found {
		tabClass := "has-tabs"
		if len(s.tabs) == 0 {
			tabClass = "no-tabs"
			s.tabs = []tab{{start: s.start, key: "instructions-for-all-platforms"}}
		}

		nav, err := navBar(s.tabs)
		if err != nil {
			return nil, err
		}
		if !s.hasEnd {
			return nil, errors.New("{start_tabs} section has no {end_tabs}")
		}
		if !s.hasStart {
			return nil, errors.New("{start_tabs} is missing")
		}
		blocks, err := contentBlocks(s, lines)
		if err != nil {
			return nil, err
		}
		rendered := `<div class="tabbed-section ` + tabClass + `" markdown="1">` + "\n" +
			nav + "\n" +
			"<div class=\"blocks\">\n" + blocks + "\n</div>\n</div>"

		next := make([]string, 0, len(lines)-(s.end-s.start))
		next = append(next, lines[:s.start]...)
		next = append(next, rendered)
		next = append(next, lines[s.end+1:]...)
		lines = next
		s = parseTabs(lines)
	}
	return lines, nil
}

func navBar(tabs []tab) (string, error) {
	items := make([]string, 0, len(tabs))
	for i, t := range tabs {
		label, ok := labels[t.key]
		if !ok {
			return "", errors.New("tab '" + t.key + "' is not present in TAB_SECTION_LABELS in zerver/lib/markdown/tabbed_sections.py")
		}
		class := ""
		if i == 0 {
			class = "active"
		}
		items = append(items, `<li class="`+class+`" data-tab-key="`+t.key+`" tabindex="0">`+label+`</li>`)
	}
	return "<ul class=\"nav\">\n" + strings.Join(items, "\n") + "\n</ul>", nil
}

func contentBlocks(s section, lines []string) (string, error) {
	blocks := make([]string, 0, len(s.tabs))
	for i, t := range s.tabs {
		from := t.start + 1
		to := s.end
		if i+1 < len(s.tabs) {
			to = s.tabs[i+1].start
		}
		if from > to || to > len(lines) {
			return "", errors.New("malformed tabbed section")
		}
		content := strings.TrimSpace(strings.Join(lines[from:to], "\n"))
		class := ""
		if i == 0 {
			class = "active"
		}
		blocks = append(blocks, `<div class="tab-content `+class+`" data-tab-key="`+t.key+`" markdown="1">`+"\n\n"+content+"\n\n</div>")
	}
	return strings.Join(blocks, "\n"), nil
}

// Document turns a raw document into the lines Run consumes, applying the
// same universal-newline translation Python performs when the upstream reads
// a file: CRLF and lone CR both become LF. Splitting without it would leave a
// trailing "\r" on every line, the marker regexes would never match, and a
// CRLF document would pass through silently -- a fallback, not an error.
func Document(raw []byte) []string {
	s := strings.ReplaceAll(string(raw), "\r\n", "\n")
	s = strings.ReplaceAll(s, "\r", "\n")
	return strings.Split(s, "\n")
}
