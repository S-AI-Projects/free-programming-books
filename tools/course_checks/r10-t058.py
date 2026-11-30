#!/usr/bin/env python3
"""
R10-T058: Markdown Ordering and Formatting Checker
Part of free-programming-books test suite.

Targeted Selected Section & Entries (casts/free-podcasts-screencasts-uk.md):
Section: ### Новини та розробка (Line 6)
Entries:
1. DOU Podcast: https://soundcloud.com/doupodcast (Line 8)
2. Потестим в проді: https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095 (Line 9)

Requirements:
- Python 3 standard library only.
- Scoped to casts/free-podcasts-screencasts-uk.md and target section.
- Validates Markdown list formatting, link structure, and whitespace.
- Validates heading hierarchy (### for sections, #### for subsections).
- Validates alphabetical ordering rules per docs/CONTRIBUTING.md.
- Preserves non-English Unicode characters (Cyrillic) and full URLs without modification.
- Preserves and reports source line numbers in all validation results.
- Self-test suite (--self-test) testing all positive and negative fixture cases offline.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


TARGET_SECTION = "Новини та розробка"

SELECTED_ENTRIES = [
    {
        "id": "dou_podcast",
        "title": "DOU Podcast",
        "url": "https://soundcloud.com/doupodcast",
        "expected_line": 8,
        "format": "Podcast",
    },
    {
        "id": "potestym_v_prodi",
        "title": "Потестим в проді",
        "url": "https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095",
        "expected_line": 9,
        "format": "Podcast",
    },
]


@dataclasses.dataclass
class EntryResult:
    line_number: int
    raw_line: str
    is_valid: bool
    title: Optional[str] = None
    url: Optional[str] = None
    format_tag: Optional[str] = None
    extra: Optional[str] = None
    errors: List[str] = dataclasses.field(default_factory=list)
    warnings: List[str] = dataclasses.field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "line_number": self.line_number,
            "raw_line": self.raw_line,
            "is_valid": self.is_valid,
            "title": self.title,
            "url": self.url,
            "format_tag": self.format_tag,
            "extra": self.extra,
            "errors": self.errors,
            "warnings": self.warnings,
        }


@dataclasses.dataclass
class SectionResult:
    file_path: str
    section_name: str
    heading_line: int
    heading_level: int
    is_valid: bool
    entries: List[EntryResult] = dataclasses.field(default_factory=list)
    errors: List[str] = dataclasses.field(default_factory=list)
    warnings: List[str] = dataclasses.field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "file_path": self.file_path,
            "section_name": self.section_name,
            "heading_line": self.heading_line,
            "heading_level": self.heading_level,
            "is_valid": self.is_valid,
            "entries": [e.to_dict() for e in self.entries],
            "errors": self.errors,
            "warnings": self.warnings,
        }


def parse_and_validate_entry(raw_line: str, line_number: int) -> EntryResult:
    """
    Validates Markdown list syntax for an individual podcast entry.
    Preserves exact Unicode characters and URL structures without mutation.
    """
    line = raw_line.rstrip("\r\n")
    errors: List[str] = []
    warnings: List[str] = []
    title: Optional[str] = None
    url: Optional[str] = None
    format_tag: Optional[str] = None
    extra: Optional[str] = None

    # Step 1: Bullet syntax validation
    content = line
    if line.startswith("* "):
        content = line[2:]
    elif line.startswith("- ") or line.startswith("+ "):
        errors.append(f"Incorrect bullet marker at line {line_number}: list entries must use '* ' (found '{line[:2]}')")
        content = line[2:]
    elif line.startswith("*["):
        errors.append(f"Malformed bullet at line {line_number}: missing space between '*' and '['")
        content = line[1:]
    elif re.match(r"^\s*[\*\-\+]\s+", line):
        errors.append(f"Incorrect row indentation at line {line_number}: bullet must start at column 0 without leading spaces")
        content = re.sub(r"^\s*[\*\-\+]\s+", "", line)
    else:
        errors.append(f"Malformed row at line {line_number}: missing mandatory '* ' bullet prefix")
        content = line.strip()

    # Step 2: Markdown Link syntax validation [Title](URL)
    # Prohibit space between ']' and '(': [Title] (URL) per docs/CONTRIBUTING.md
    space_match = re.search(r"\]\s+\(", content)
    if space_match:
        errors.append(
            f"Malformed Markdown link at line {line_number}: space between ']' and '(' is prohibited"
        )

    bracket_open = content.find("[")
    if bracket_open == -1:
        errors.append(f"Malformed Markdown entry at line {line_number}: missing opening '[' bracket for title")
    else:
        bracket_close = content.find("]", bracket_open + 1)
        if bracket_close == -1:
            errors.append(f"Malformed Markdown entry at line {line_number}: unclosed '[' bracket in title")
        else:
            title = content[bracket_open + 1 : bracket_close]
            if not title.strip():
                errors.append(f"Missing title at line {line_number}: link title in brackets is empty")

            paren_open = content.find("(", bracket_close)
            if paren_open == -1:
                errors.append(f"Malformed Markdown link at line {line_number}: missing opening '(' for URL")
            else:
                # Balanced parenthesis parsing to handle URLs with parentheses
                depth = 1
                paren_close = -1
                for idx in range(paren_open + 1, len(content)):
                    if content[idx] == "(":
                        depth += 1
                    elif content[idx] == ")":
                        depth -= 1
                        if depth == 0:
                            paren_close = idx
                            break

                if depth != 0 or paren_close == -1:
                    errors.append(f"Malformed Markdown link at line {line_number}: unclosed parenthesis ')' in URL")
                    url = content[paren_open + 1 :].strip()
                    remainder = ""
                else:
                    url = content[paren_open + 1 : paren_close].strip()
                    remainder = content[paren_close + 1 :]

                if not url:
                    errors.append(f"Missing URL at line {line_number}: Markdown link has an empty target URL")
                elif not (url.startswith("http://") or url.startswith("https://")):
                    errors.append(
                        f"Invalid URL scheme at line {line_number}: URL must start with 'http://' or 'https://' (found '{url}')"
                    )

                # Step 3: Suffix format and author metadata validation
                # docs/CONTRIBUTING.md: Put a single space between the link and its format: (Format)
                if remainder:
                    # Check for format tag like (Podcast) or (Screencast)
                    fmt_match = re.search(r"^\s*\((\s*[^)]+)\)", remainder)
                    if remainder.startswith(" (") and fmt_match:
                        format_tag = fmt_match.group(1).strip()
                        after_fmt = remainder[fmt_match.end() :].strip()
                        if after_fmt:
                            extra = after_fmt
                    elif remainder.startswith("(") and fmt_match:
                        errors.append(
                            f"Formatting violation at line {line_number}: single space required between link and format '(...)'"
                        )
                        format_tag = fmt_match.group(1).strip()
                    elif remainder.startswith(" - "):
                        extra = remainder[3:].strip()
                    elif remainder.strip() == "":
                        warnings.append(f"Trailing whitespace detected at line {line_number}")
                    else:
                        errors.append(
                            f"Malformed trailing metadata at line {line_number}: unexpected suffix '{remainder.strip()}'"
                        )

    is_valid = len(errors) == 0
    return EntryResult(
        line_number=line_number,
        raw_line=line,
        is_valid=is_valid,
        title=title,
        url=url,
        format_tag=format_tag,
        extra=extra,
        errors=errors,
        warnings=warnings,
    )


def normalize_title_for_sorting(title: str) -> str:
    """
    Normalizes a title for alphabetical sorting per docs/CONTRIBUTING.md:
    Case-insensitive, Unicode NFKC normalized.
    """
    norm = unicodedata.normalize("NFKC", title).strip()
    return norm.casefold()


def validate_ordering(entries: List[EntryResult]) -> List[str]:
    """
    Validates alphabetical ordering between consecutive entries per docs/CONTRIBUTING.md.
    Returns list of ordering violation error messages.
    """
    ordering_errors: List[str] = []
    for i in range(len(entries) - 1):
        curr_entry = entries[i]
        next_entry = entries[i + 1]

        if not curr_entry.title or not next_entry.title:
            continue

        curr_norm = normalize_title_for_sorting(curr_entry.title)
        next_norm = normalize_title_for_sorting(next_entry.title)

        if curr_norm > next_norm:
            msg = (
                f"Alphabetical ordering violation between line {curr_entry.line_number} and line {next_entry.line_number}: "
                f"'{curr_entry.title}' must not precede '{next_entry.title}' "
                f"(expected alphabetical order per CONTRIBUTING.md)"
            )
            ordering_errors.append(msg)

    return ordering_errors


def parse_and_validate_file(
    file_path: str | Path,
    target_section: str = TARGET_SECTION,
) -> SectionResult:
    """
    Parses a markdown file, validates heading hierarchy,
    and validates syntax & ordering of entries in the target section.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Catalogue file not found at: {file_path}")

    with path.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    section_heading_line = -1
    section_heading_level = 0
    in_target_section = False
    section_entries: List[EntryResult] = []
    section_errors: List[str] = []
    section_warnings: List[str] = []

    # Validate overall heading hierarchy across file
    for idx, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if line.startswith("#"):
            heading_match = re.match(r"^(#+)\s*(.*)$", line)
            if heading_match:
                hashes = heading_match.group(1)
                title = heading_match.group(2).strip()
                level = len(hashes)

                # Repository rule: sections must be level 3 (###), subsections level 4 (####)
                # Level 1 (#) and Level 2 (##) are not permitted for content sections
                if title.lower() != "index":
                    if level == 1 or level == 2:
                        section_errors.append(
                            f"Heading hierarchy violation at line {idx}: section headings must be level 3 ('###'), found level {level} ('{hashes}')"
                        )
                    elif level > 4:
                        section_errors.append(
                            f"Heading hierarchy violation at line {idx}: deepest allowed heading is level 4 ('####'), found level {level} ('{hashes}')"
                        )

                # Check if this is the target section
                clean_title = re.sub(r"<[^>]+>", "", title).strip()
                if target_section.lower() in clean_title.lower():
                    in_target_section = True
                    section_heading_line = idx
                    section_heading_level = level
                    continue
                elif in_target_section:
                    # Next section reached, stop gathering entries
                    in_target_section = False
                    break
            continue

        if in_target_section:
            if line.startswith("*") or line.startswith("-") or re.match(r"^\s*\[", line):
                entry_res = parse_and_validate_entry(raw_line, idx)
                section_entries.append(entry_res)

    if section_heading_line == -1:
        section_errors.append(f"Target section '{target_section}' not found in file")
        return SectionResult(
            file_path=str(path),
            section_name=target_section,
            heading_line=-1,
            heading_level=0,
            is_valid=False,
            entries=[],
            errors=section_errors,
            warnings=section_warnings,
        )

    # Validate heading level of the section itself
    if section_heading_level != 3:
        section_errors.append(
            f"Heading hierarchy violation at line {section_heading_line}: target section heading must be level 3 ('###'), found level {section_heading_level}"
        )

    # Validate individual entries validity
    for entry in section_entries:
        if not entry.is_valid:
            section_errors.extend(entry.errors)
        section_warnings.extend(entry.warnings)

    # Validate alphabetical ordering of entries
    ordering_errors = validate_ordering(section_entries)
    if ordering_errors:
        section_errors.extend(ordering_errors)

    is_valid = len(section_errors) == 0
    return SectionResult(
        file_path=str(path),
        section_name=target_section,
        heading_line=section_heading_line,
        heading_level=section_heading_level,
        is_valid=is_valid,
        entries=section_entries,
        errors=section_errors,
        warnings=section_warnings,
    )


# Offline Test Fixtures Definition
DEFAULT_OFFLINE_FIXTURES = [
    {
        "id": "fixture_01_valid_dou_podcast",
        "name": "Valid DOU Podcast entry",
        "input": "* [DOU Podcast](https://soundcloud.com/doupodcast) (Podcast)",
        "expected_valid": True,
        "expected_title": "DOU Podcast",
        "expected_url": "https://soundcloud.com/doupodcast",
        "expected_format": "Podcast",
        "expected_error": None,
    },
    {
        "id": "fixture_02_valid_potestym_v_prodi",
        "name": "Valid Потестим в проді entry (Ukrainian Cyrillic Unicode)",
        "input": "* [Потестим в проді](https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095) (Podcast)",
        "expected_valid": True,
        "expected_title": "Потестим в проді",
        "expected_url": "https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095",
        "expected_format": "Podcast",
        "expected_error": None,
    },
    {
        "id": "fixture_03_malformed_entry",
        "name": "Malformed Markdown entry (space between ']' and '(' prohibited)",
        "input": "* [DOU Podcast] (https://soundcloud.com/doupodcast) (Podcast)",
        "expected_valid": False,
        "expected_title": "DOU Podcast",
        "expected_url": "https://soundcloud.com/doupodcast",
        "expected_format": "Podcast",
        "expected_error": "space between ']' and '(' is prohibited",
    },
    {
        "id": "fixture_04_incorrect_heading_hierarchy",
        "name": "Incorrect heading hierarchy (level 2 '##' used instead of level 3 '###')",
        "input_markdown": "### Index\n\n* [Новини та розробка](#новини-та-розробка)\n\n\n## Новини та розробка\n\n* [DOU Podcast](https://soundcloud.com/doupodcast) (Podcast)\n",
        "expected_valid": False,
        "expected_error": "Heading hierarchy violation",
    },
    {
        "id": "fixture_05_incorrect_entry_ordering",
        "name": "Incorrect entry ordering (Cyrillic entry placed before Latin entry)",
        "input_markdown": "### Index\n\n* [Новини та розробка](#новини-та-розробка)\n\n\n### Новини та розробка\n\n* [Потестим в проді](https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095) (Podcast)\n* [DOU Podcast](https://soundcloud.com/doupodcast) (Podcast)\n",
        "expected_valid": False,
        "expected_error": "Alphabetical ordering violation",
    },
    {
        "id": "fixture_06_valid_unicode_text",
        "name": "Valid non-English Unicode Ukrainian text preserved without mutation",
        "input": "* [Асинхронний Python та хмарна архітектура](https://example.com/podcast) (Podcast)",
        "expected_valid": True,
        "expected_title": "Асинхронний Python та хмарна архітектура",
        "expected_url": "https://example.com/podcast",
        "expected_format": "Podcast",
        "expected_error": None,
    },
    {
        "id": "fixture_07_valid_markdown_links_preserved",
        "name": "Valid Markdown link with percent-encoding, query, and fragment preserved",
        "input": "* [DOU Podcast Specials](https://soundcloud.com/doupodcast/sets/tech-trends?season=2026#ep-12) (Podcast)",
        "expected_valid": True,
        "expected_title": "DOU Podcast Specials",
        "expected_url": "https://soundcloud.com/doupodcast/sets/tech-trends?season=2026#ep-12",
        "expected_format": "Podcast",
        "expected_error": None,
    },
]


def run_self_test(
    catalogue_file: str = "casts/free-podcasts-screencasts-uk.md",
    simulate_failure: bool = False,
) -> bool:
    """
    Executes offline self-test suite covering all 7 fixtures and the live catalogue file.
    Exits with status code 1 if any assertion fails, 0 if all pass.
    """
    print("=" * 80)
    print("RUNNING OFFLINE SELF-TEST SUITE: R10-T058 (Ordering & Formatting)")
    print(f"Python Version: {sys.version.split()[0]}")
    print(f"Internet Access Required: NO (100% offline string & markdown validation)")
    print("=" * 80)

    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    failure_details: List[str] = []

    print("\n--- [Part 1/2] Evaluating 7 Core Ordering & Formatting Fixtures ---")

    for tc in DEFAULT_OFFLINE_FIXTURES:
        total_tests += 1
        tc_id = tc["id"]
        name = tc["name"]
        expected_valid = tc["expected_valid"]

        passed = True
        reasons = []

        # Case A: Document-level fixtures (heading hierarchy or ordering)
        if "input_markdown" in tc:
            md_text = tc["input_markdown"]
            # Create a temporary simulation by parsing lines
            lines = md_text.splitlines(keepends=True)
            import tempfile
            with tempfile.NamedTemporaryFile("w+", encoding="utf-8", suffix=".md") as tmp:
                tmp.writelines(lines)
                tmp.flush()
                res = parse_and_validate_file(tmp.name, target_section=TARGET_SECTION)

            if res.is_valid != expected_valid:
                passed = False
                reasons.append(f"Validity mismatch: expected {expected_valid}, got {res.is_valid}. Errors: {res.errors}")

            if tc.get("expected_error"):
                exp_err = tc["expected_error"].lower()
                all_err_str = " ".join(res.errors).lower()
                if exp_err not in all_err_str:
                    passed = False
                    reasons.append(f"Expected error substring '{tc['expected_error']}' not found in errors: {res.errors}")

        # Case B: Line-level entry fixtures
        else:
            raw_input = tc["input"]
            actual = parse_and_validate_entry(raw_input, line_number=total_tests)

            if actual.is_valid != expected_valid:
                passed = False
                reasons.append(f"Validity mismatch: expected {expected_valid}, got {actual.is_valid}. Errors: {actual.errors}")

            if tc.get("expected_title") and actual.title != tc["expected_title"]:
                passed = False
                reasons.append(f"Title mismatch: expected '{tc['expected_title']}', got '{actual.title}'")

            if tc.get("expected_url") and actual.url != tc["expected_url"]:
                passed = False
                reasons.append(f"URL mismatch: expected '{tc['expected_url']}', got '{actual.url}'")

            if tc.get("expected_format") and actual.format_tag != tc["expected_format"]:
                passed = False
                reasons.append(f"Format tag mismatch: expected '{tc['expected_format']}', got '{actual.format_tag}'")

            if tc.get("expected_error"):
                exp_err = tc["expected_error"].lower()
                all_err_str = " ".join(actual.errors).lower()
                if exp_err not in all_err_str:
                    passed = False
                    reasons.append(f"Expected error substring '{tc['expected_error']}' not found in actual errors: {actual.errors}")

        status_str = "PASS" if passed else "FAIL"
        print(f"[{status_str}] {tc_id}: {name}")
        if passed:
            passed_tests += 1
        else:
            failed_tests += 1
            msg = f"{tc_id} failed: " + "; ".join(reasons)
            failure_details.append(msg)
            print(f"       ERROR: {msg}")

    # Part 2: Validate Scoped Section in Actual Target Catalogue File
    print("\n--- [Part 2/2] Validating Scoped Section in Actual Catalogue File ---")
    cat_path = Path(catalogue_file)
    if not cat_path.is_file():
        total_tests += 1
        failed_tests += 1
        msg = f"Catalogue file not found at '{catalogue_file}'"
        failure_details.append(msg)
        print(f"[FAIL] {msg}")
    else:
        sec_res = parse_and_validate_file(cat_path, target_section=TARGET_SECTION)
        print(f"Parsed section '### {sec_res.section_name}' at line {sec_res.heading_line}:")

        total_tests += 1
        if sec_res.is_valid:
            passed_tests += 1
            print(f"[PASS] Section heading line {sec_res.heading_line}: valid level {sec_res.heading_level} heading hierarchy")
        else:
            failed_tests += 1
            msg = f"Section validation failed: {sec_res.errors}"
            failure_details.append(msg)
            print(f"[FAIL] Section heading line {sec_res.heading_line}: {msg}")

        # Validate each of the two selected entries
        for spec in SELECTED_ENTRIES:
            total_tests += 1
            e_id = spec["id"]
            e_title = spec["title"]
            e_url = spec["url"]
            e_line = spec["expected_line"]

            matched = [e for e in sec_res.entries if e.line_number == e_line]
            if not matched:
                failed_tests += 1
                msg = f"Expected entry '{e_title}' not found at line {e_line}"
                failure_details.append(msg)
                print(f"[FAIL] Line {e_line}: {msg}")
                continue

            entry = matched[0]
            entry_passed = True
            entry_reasons = []

            if not entry.is_valid:
                entry_passed = False
                entry_reasons.append(f"Validation failed: {entry.errors}")
            if entry.title != e_title:
                entry_passed = False
                entry_reasons.append(f"Title mismatch: expected '{e_title}', got '{entry.title}'")
            if entry.url != e_url:
                entry_passed = False
                entry_reasons.append(f"URL mismatch: expected '{e_url}', got '{entry.url}'")
            if entry.line_number != e_line:
                entry_passed = False
                entry_reasons.append(f"Line number mismatch: expected {e_line}, got {entry.line_number}")

            if entry_passed:
                passed_tests += 1
                print(f"[PASS] Line {entry.line_number}: [{entry.title}]({entry.url}) ({entry.format_tag})")
            else:
                failed_tests += 1
                msg = f"Entry at line {e_line} failed: " + "; ".join(entry_reasons)
                failure_details.append(msg)
                print(f"[FAIL] Line {e_line}: {msg}")

    # Deliberately simulate failure if requested
    if simulate_failure:
        total_tests += 1
        failed_tests += 1
        failure_details.append("Deliberately triggered simulated failure for verification")
        print("\n[SIMULATED] Deliberately triggered assertion failure as requested via --simulate-failure")

    print("\n" + "=" * 80)
    print(f"SELF-TEST SUMMARY: Total={total_tests}, Passed={passed_tests}, Failed={failed_tests}")
    print("=" * 80)

    if failed_tests > 0:
        print("\nFAILURES DETECTED:")
        for fd in failure_details:
            print(f"  * {fd}")
        return False

    print("\nALL OFFLINE SELF-TEST ASSERTIONS PASSED SUCCESSFULLY.")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="R10-T058: Markdown Ordering and Formatting Checker for free-programming-books"
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="casts/free-podcasts-screencasts-uk.md",
        help="Path to catalogue file (default: casts/free-podcasts-screencasts-uk.md)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run offline self-test test suite against fixtures and exit",
    )
    parser.add_argument(
        "--simulate-failure",
        action="store_true",
        help="Simulate a failing assertion during self-test to verify non-zero exit code",
    )
    parser.add_argument(
        "--section",
        default=TARGET_SECTION,
        help=f"Target section name to validate (default: '{TARGET_SECTION}')",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output validation results in JSON format",
    )
    args = parser.parse_args()

    if args.self_test:
        success = run_self_test(
            catalogue_file=args.file,
            simulate_failure=args.simulate_failure,
        )
        return 0 if success else 1

    try:
        sec_res = parse_and_validate_file(args.file, target_section=args.section)
    except Exception as exc:
        print(f"Error checking file '{args.file}': {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(sec_res.to_dict(), ensure_ascii=False, indent=2))
    else:
        status_tag = "VALID" if sec_res.is_valid else "INVALID"
        print("=" * 80)
        print(f"R10-T058 Ordering and Formatting Report: {args.file}")
        print(f"Target Section: '### {sec_res.section_name}' (Line {sec_res.heading_line})")
        print(f"Overall Status: {status_tag}")
        print("=" * 80)

        for e in sec_res.entries:
            e_tag = "PASS" if e.is_valid else "FAIL"
            fmt_str = f" ({e.format_tag})" if e.format_tag else ""
            print(f"[{e_tag}] Line {e.line_number}: [{e.title}]({e.url}){fmt_str}")
            for err in e.errors:
                print(f"       ERROR: {err}")
            for warn in e.warnings:
                print(f"       WARN : {warn}")

        if sec_res.errors:
            print("\nSection-Level Errors:")
            for err in sec_res.errors:
                print(f"  * {err}")

        print("-" * 80)
        print(f"Total Entries Evaluated: {len(sec_res.entries)}, Section Valid: {sec_res.is_valid}")
        if not sec_res.is_valid:
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
