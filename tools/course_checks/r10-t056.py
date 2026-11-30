#!/usr/bin/env python3
"""
R10-T056: Offline Course Entry Checker for courses/free-courses-zh.md
Part of free-programming-books test suite.

Targeted Selected Entries:
1. freeCodeCamp: https://chinese.freecodecamp.org (Line 13)
2. 初学者的生成式 AI .NET - 一门课程:
   https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh (Line 18)
3. 动手学深度学习:
   https://zh.d2l.ai/index.html (Line 19)

Requirements:
- Python 3 standard library only.
- Scoped strictly to the selected entries in courses/free-courses-zh.md.
- Preserves original source line numbers in every result.
- Validates Markdown link formatting, URLs, Chinese text, and query/fragment structures.
- Distinguishes parsing/formatting errors from optional network availability checks.
- Provides comprehensive offline fixture-based self-testing (--self-test).
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


# Targeted entries specification in courses/free-courses-zh.md
SELECTED_ENTRIES = [
    {
        "id": "freecodecamp",
        "title": "freeCodeCamp",
        "url": "https://chinese.freecodecamp.org",
        "expected_line": 13,
        "match": lambda line: "chinese.freecodecamp.org" in line,
    },
    {
        "id": "genai_dotnet",
        "title": "初学者的生成式 AI .NET - 一门课程",
        "url": "https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh",
        "expected_line": 18,
        "match": lambda line: "Generative-AI-for-beginners-dotnet" in line,
    },
    {
        "id": "d2l",
        "title": "动手学深度学习",
        "url": "https://zh.d2l.ai/index.html",
        "expected_line": 19,
        "match": lambda line: "zh.d2l.ai" in line,
    },
]

PROHIBITED_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "buff.ly",
    "ow.ly",
    "youtu.be",
}

PROHIBITED_TRACKING_KEYS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
}


@dataclasses.dataclass
class ValidationResult:
    line_number: int
    raw_line: str
    is_valid: bool
    title: Optional[str] = None
    url: Optional[str] = None
    extra: Optional[str] = None
    errors: List[str] = dataclasses.field(default_factory=list)
    warnings: List[str] = dataclasses.field(default_factory=list)
    network_checked: bool = False
    network_status: Optional[int] = None
    network_message: Optional[str] = None
    network_warning: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "line_number": self.line_number,
            "raw_line": self.raw_line,
            "is_valid": self.is_valid,
            "title": self.title,
            "url": self.url,
            "extra": self.extra,
            "errors": self.errors,
            "warnings": self.warnings,
            "network_checked": self.network_checked,
            "network_status": self.network_status,
            "network_message": self.network_message,
            "network_warning": self.network_warning,
        }


def parse_and_validate_line(line: str, line_number: int) -> ValidationResult:
    """
    Parses and validates a single Markdown course list row.
    Strictly preserves line_number in output.
    """
    raw = line.rstrip("\r\n")
    errors: List[str] = []
    warnings: List[str] = []
    title: Optional[str] = None
    url: Optional[str] = None
    extra: Optional[str] = None

    # Step 1: Validate row bullet prefix
    content = raw
    if raw.startswith("* "):
        content = raw[2:]
    elif raw.startswith("- ") or raw.startswith("+ "):
        errors.append(f"Incorrect row bullet formatting: must start with '* ', found '{raw[:2]}'")
        content = raw[2:]
    elif raw.startswith("*["):
        errors.append("Malformed row bullet: missing space between '*' and '['")
        content = raw[1:]
    elif re.match(r"^\s*[\*\-\+]\s+", raw):
        errors.append("Incorrect row indentation: bullet must start at column 0 without leading spaces")
        content = re.sub(r"^\s*[\*\-\+]\s+", "", raw)
    else:
        errors.append("Incorrectly formatted resource row: missing mandatory '* ' bullet prefix")
        content = raw.strip()

    # Step 2: Validate Markdown link syntax [Title](URL)
    # Check space between bracket and parenthesis: [Title] (URL)
    space_between_match = re.search(r"\]\s+\(", content)
    if space_between_match:
        errors.append("Malformed Markdown link: space between ']' and '(' is prohibited")

    # Locate title brackets '[' and ']'
    bracket_open = content.find("[")
    if bracket_open == -1:
        errors.append("Malformed Markdown link: missing opening bracket '[' for title")
    else:
        bracket_close = content.find("]", bracket_open + 1)
        if bracket_close == -1:
            errors.append("Malformed Markdown link: unclosed title bracket '['")
        else:
            title = content[bracket_open + 1 : bracket_close]
            if not title.strip():
                errors.append("Missing title: Markdown link has an empty title")

            # Look for '(' immediately following ']' (or skipping illegal space if present)
            paren_open = content.find("(", bracket_close)
            if paren_open == -1:
                errors.append("Malformed Markdown link: missing opening parenthesis '(' for URL")
            else:
                # Balanced parenthesis parsing for URLs containing parentheses
                paren_depth = 1
                paren_close = -1
                for idx in range(paren_open + 1, len(content)):
                    if content[idx] == "(":
                        paren_depth += 1
                    elif content[idx] == ")":
                        paren_depth -= 1
                        if paren_depth == 0:
                            paren_close = idx
                            break

                if paren_depth != 0 or paren_close == -1:
                    errors.append("Malformed Markdown link: unclosed parenthesis ')' in URL")
                    url = content[paren_open + 1 :].strip()
                    trailing = ""
                else:
                    url = content[paren_open + 1 : paren_close].strip()
                    trailing = content[paren_close + 1 :]

                if not url:
                    errors.append("Missing URL: Markdown link has an empty target URL")

                # Step 3: Validate trailing creator/metadata separator
                if trailing:
                    if trailing.startswith(" - "):
                        extra = trailing[3:].strip()
                    elif trailing.strip() == "":
                        warnings.append("Trailing whitespace detected after closing parenthesis")
                    else:
                        errors.append(
                            f"Malformed creator/metadata separator: must start with ' - ' (space-dash-space), found '{trailing.strip()}'"
                        )

    # Step 4: Validate URL structure, scheme, encoding, and parameters
    if url:
        _validate_url(url, errors, warnings)

    is_valid = len(errors) == 0
    return ValidationResult(
        line_number=line_number,
        raw_line=raw,
        is_valid=is_valid,
        title=title,
        url=url,
        extra=extra,
        errors=errors,
        warnings=warnings,
    )


def _validate_url(url: str, errors: List[str], warnings: List[str]) -> None:
    """Validates URL structure, schemes, host, percent-encoding, and parameters."""
    if " " in url or "\t" in url or "\n" in url:
        errors.append("URL contains invalid whitespace characters")

    try:
        split = urllib.parse.urlsplit(url)
    except Exception as exc:
        errors.append(f"Malformed URL syntax: {exc}")
        return

    # Scheme validation
    if not split.scheme:
        errors.append("Missing URL scheme: URL must begin with 'http://' or 'https://'")
    elif split.scheme.lower() not in ("http", "https"):
        errors.append(
            f"Unsupported URL scheme '{split.scheme}': only 'http' and 'https' are permitted"
        )

    # Host/Netloc validation
    if split.scheme.lower() in ("http", "https"):
        if not split.netloc:
            errors.append("Malformed URL: missing domain/host in URL")
        else:
            host = split.hostname or split.netloc.split(":")[0]
            # Strip IPv6 bracket notation if present
            if host.startswith("[") and host.endswith("]"):
                host = host[1:-1]

            # Validate host name (support ASCII and IDN / Internationalized Domain Names)
            try:
                host.encode("idna")
            except Exception:
                # Fallback check for Unicode domain characters
                if not any(c.isalnum() for c in host):
                    errors.append(f"Invalid host/domain name in URL: '{host}'")

            # Check for prohibited shortener domains
            host_lower = host.lower()
            if host_lower in PROHIBITED_SHORTENERS or any(
                host_lower.endswith("." + s) for s in PROHIBITED_SHORTENERS
            ):
                errors.append(f"Prohibited shortened URL: '{host}' is an unauthorized URL shortener")

    # Root domain trailing slash check per CONTRIBUTING.md guidelines
    if split.netloc and (split.path == "/" or split.path == "") and not split.query and not split.fragment:
        if split.path == "/":
            warnings.append(
                f"Style recommendation: strip trailing slash on root domain: '{url}' -> '{url.rstrip('/')}'"
            )

    # Validate percent-encoding
    percent_matches = re.finditer(r"%([0-9a-fA-F]{0,2})", url)
    for pm in percent_matches:
        hex_digits = pm.group(1)
        if len(hex_digits) < 2:
            errors.append(
                f"Malformed percent-encoding in URL: incomplete hex sequence '%{hex_digits}'"
            )
            break

    # Prohibit tracking query parameters per CONTRIBUTING.md
    if split.query:
        try:
            params = urllib.parse.parse_qsl(split.query, keep_blank_values=True)
            for key, _ in params:
                if key.lower() in PROHIBITED_TRACKING_KEYS:
                    errors.append(f"Prohibited tracking parameter '{key}' found in URL query")
        except Exception as exc:
            errors.append(f"Malformed query string: {exc}")


def check_network_availability(
    result: ValidationResult,
    max_retries: int = 3,
    timeout_sec: float = 6.0,
    retry_delay_sec: float = 1.0,
) -> ValidationResult:
    """
    Optional network availability checker.
    Requirement: Never classify a resource as dead based on a single failed HTTP request.
    Distinguishes format validation from network reachability.
    """
    if not result.url or not result.is_valid:
        result.network_checked = True
        result.network_status = None
        result.network_message = "Skipped network check: entry has parsing/format errors"
        return result

    result.network_checked = True
    last_error: Optional[str] = None
    last_status: Optional[int] = None

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; FreeProgrammingBooksChecker/1.0; +https://github.com/EbookFoundation/free-programming-books)"
    }

    # Percent-encode any raw Unicode characters for urllib HTTP request
    parsed = urllib.parse.urlsplit(result.url)
    encoded_path = urllib.parse.quote(parsed.path, safe="/:@&=+$,-_.!~*'()")
    encoded_query = urllib.parse.quote(parsed.query, safe="/:@&=+$,-_.!~*'()?#")
    encoded_url = urllib.parse.urlunsplit(
        (parsed.scheme, parsed.netloc, encoded_path, encoded_query, parsed.fragment)
    )

    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(encoded_url, headers=headers, method="HEAD")
            with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                status = resp.status
                result.network_status = status
                result.network_message = f"HTTP {status} OK (attempt {attempt}/{max_retries})"
                result.network_warning = False
                return result
        except urllib.error.HTTPError as http_err:
            last_status = http_err.code
            last_error = f"HTTP {http_err.code} {http_err.reason}"
            # Gated / Rate-limited / Method Not Allowed responses indicate the server is alive
            if http_err.code in (401, 403, 405, 429):
                result.network_status = http_err.code
                result.network_message = (
                    f"HTTP {http_err.code} received (server reachable, access gated or rate-limited; attempt {attempt}/{max_retries})"
                )
                result.network_warning = True
                return result
            # Try GET if HEAD returned 404 or other code on first attempt
            if attempt == 1:
                try:
                    get_req = urllib.request.Request(encoded_url, headers=headers, method="GET")
                    with urllib.request.urlopen(get_req, timeout=timeout_sec) as get_resp:
                        result.network_status = get_resp.status
                        result.network_message = (
                            f"HTTP {get_resp.status} OK via GET fallback (attempt 1/{max_retries})"
                        )
                        result.network_warning = False
                        return result
                except urllib.error.HTTPError as get_http_err:
                    last_status = get_http_err.code
                    last_error = f"HTTP {get_http_err.code} {get_http_err.reason}"
                except Exception as get_exc:
                    last_error = str(get_exc)
        except Exception as exc:
            last_error = str(exc)

        if attempt < max_retries:
            time.sleep(retry_delay_sec)

    # Retries exhausted
    result.network_status = last_status
    result.network_warning = True
    result.network_message = (
        f"Network check indeterminate: failed across all {max_retries} attempts ({last_error}). Note: Not classified as dead per policy."
    )
    return result


def parse_scoped_catalogue_file(
    file_path: str | Path,
    all_entries: bool = False,
    check_network: bool = False,
) -> List[ValidationResult]:
    """
    Parses courses/free-courses-zh.md.
    By default, strictly scopes to the three selected entries while preserving their exact line numbers.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Catalogue file not found: {file_path}")

    with path.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    results: List[ValidationResult] = []

    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        # If not all_entries, strictly scope to selected catalogue entries
        if not all_entries:
            matched = any(entry["match"](raw_line) for entry in SELECTED_ENTRIES)
            if not matched:
                continue

        # Skip headers or empty lines if parsing all entries
        if all_entries and (not stripped.startswith("*") and not stripped.startswith("-")):
            continue

        res = parse_and_validate_line(raw_line, idx)
        if check_network:
            res = check_network_availability(res)
        results.append(res)

    return results


# Built-in fixture definitions for offline testing
DEFAULT_OFFLINE_FIXTURES = [
    {
        "id": "fixture_01_valid_freecodecamp",
        "description": "Valid freeCodeCamp entry from catalogue",
        "input": "* [freeCodeCamp](https://chinese.freecodecamp.org)",
        "expected_valid": True,
        "expected_title": "freeCodeCamp",
        "expected_url": "https://chinese.freecodecamp.org",
        "expected_extra": None,
        "expected_error_substring": None,
    },
    {
        "id": "fixture_02_valid_generative_ai_dotnet",
        "description": "Valid Microsoft Generative AI .NET entry from catalogue",
        "input": "* [初学者的生成式 AI .NET - 一门课程](https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh) - Microsoft (GitHub)",
        "expected_valid": True,
        "expected_title": "初学者的生成式 AI .NET - 一门课程",
        "expected_url": "https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh",
        "expected_extra": "Microsoft (GitHub)",
        "expected_error_substring": None,
    },
    {
        "id": "fixture_03_valid_d2l",
        "description": "Valid 动手学深度学习 entry from catalogue",
        "input": "* [动手学深度学习](https://zh.d2l.ai/index.html) - d2lzh",
        "expected_valid": True,
        "expected_title": "动手学深度学习",
        "expected_url": "https://zh.d2l.ai/index.html",
        "expected_extra": "d2lzh",
        "expected_error_substring": None,
    },
    {
        "id": "fixture_04_malformed_markdown_link",
        "description": "Malformed Markdown link (space between ']' and '(' prohibited)",
        "input": "* [freeCodeCamp] (https://chinese.freecodecamp.org)",
        "expected_valid": False,
        "expected_title": "freeCodeCamp",
        "expected_url": "https://chinese.freecodecamp.org",
        "expected_extra": None,
        "expected_error_substring": "space between ']' and '(' is prohibited",
    },
    {
        "id": "fixture_05_missing_url",
        "description": "Missing URL in Markdown link",
        "input": "* [freeCodeCamp]()",
        "expected_valid": False,
        "expected_title": "freeCodeCamp",
        "expected_url": "",
        "expected_extra": None,
        "expected_error_substring": "empty target URL",
    },
    {
        "id": "fixture_06_invalid_url_scheme",
        "description": "Invalid/unsupported URL scheme (ftp://)",
        "input": "* [FTP Learning Resource](ftp://example.org/courses/intro.pdf)",
        "expected_valid": False,
        "expected_title": "FTP Learning Resource",
        "expected_url": "ftp://example.org/courses/intro.pdf",
        "expected_extra": None,
        "expected_error_substring": "Unsupported URL scheme 'ftp'",
    },
    {
        "id": "fixture_07_unicode_url",
        "description": "Unicode URL containing Chinese characters in path and query",
        "input": "* [机器学习导论](https://example.org/课程/机器学习?类别=入门)",
        "expected_valid": True,
        "expected_title": "机器学习导论",
        "expected_url": "https://example.org/课程/机器学习?类别=入门",
        "expected_extra": None,
        "expected_error_substring": None,
    },
    {
        "id": "fixture_08_query_and_fragment",
        "description": "URL containing query parameters and anchor fragment",
        "input": "* [Web 深度开发教程](https://example.org/course?topic=deep-learning&level=advanced#chapter-3) - Example Academy",
        "expected_valid": True,
        "expected_title": "Web 深度开发教程",
        "expected_url": "https://example.org/course?topic=deep-learning&level=advanced#chapter-3",
        "expected_extra": "Example Academy",
        "expected_error_substring": None,
    },
    {
        "id": "fixture_09_url_with_parentheses",
        "description": "URL containing balanced parentheses inside path",
        "input": "* [Deep Learning Wikipedia](https://zh.wikipedia.org/wiki/深度学习_(神经网络)) - Wikipedia",
        "expected_valid": True,
        "expected_title": "Deep Learning Wikipedia",
        "expected_url": "https://zh.wikipedia.org/wiki/深度学习_(神经网络)",
        "expected_extra": "Wikipedia",
        "expected_error_substring": None,
    },
    {
        "id": "fixture_10_incorrect_resource_row",
        "description": "Incorrectly formatted resource row (uses '-' bullet instead of '*')",
        "input": "- [freeCodeCamp](https://chinese.freecodecamp.org)",
        "expected_valid": False,
        "expected_title": "freeCodeCamp",
        "expected_url": "https://chinese.freecodecamp.org",
        "expected_extra": None,
        "expected_error_substring": "must start with '* '",
    },
]


def load_fixtures_from_dir(fixtures_dir: str | Path) -> List[Dict[str, Any]]:
    """Loads fixtures from work/R10-T056/fixtures.json if present, falling back to built-in."""
    p = Path(fixtures_dir) / "fixtures.json"
    if p.is_file():
        try:
            with p.open("r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    return data
        except Exception as exc:
            print(f"Warning: failed reading fixtures from '{p}': {exc}. Using built-in fixtures.", file=sys.stderr)
    return DEFAULT_OFFLINE_FIXTURES


def run_self_test(
    catalogue_file: str = "courses/free-courses-zh.md",
    fixtures_dir: str = "work/R10-T056",
    simulate_failure: bool = False,
) -> bool:
    """
    Executes offline self-tests comparing actual results with explicit expected results.
    Exits non-zero if any assertion fails.
    """
    fixtures = load_fixtures_from_dir(fixtures_dir)

    print("=" * 80)
    print("RUNNING OFFLINE SELF-TEST SUITE: R10-T056")
    print(f"Python Version: {sys.version.split()[0]}")
    print(f"Network Access: DISABLED (pure offline testing)")
    print(f"Fixtures Source: {fixtures_dir}/fixtures.json (total: {len(fixtures)})")
    print("=" * 80)

    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    failure_details: List[str] = []

    # Part 1: Run Fixture Tests
    print("\n--- [Part 1/2] Evaluating Explicit Offline Fixtures ---")
    for fix in fixtures:
        total_tests += 1
        fix_id = fix["id"]
        desc = fix["description"]
        raw_input = fix["input"]
        expected_valid = fix["expected_valid"]

        # Parse with fixed line number (e.g. total_tests)
        actual = parse_and_validate_line(raw_input, line_number=total_tests)

        test_passed = True
        reasons: List[str] = []

        if actual.is_valid != expected_valid:
            test_passed = False
            reasons.append(
                f"Validity mismatch: expected {expected_valid}, got {actual.is_valid}. Errors: {actual.errors}"
            )

        if fix.get("expected_title") is not None and actual.title != fix["expected_title"]:
            test_passed = False
            reasons.append(
                f"Title mismatch: expected '{fix['expected_title']}', got '{actual.title}'"
            )

        if fix.get("expected_url") is not None and actual.url != fix["expected_url"]:
            test_passed = False
            reasons.append(
                f"URL mismatch: expected '{fix['expected_url']}', got '{actual.url}'"
            )

        if fix.get("expected_extra") is not None and actual.extra != fix["expected_extra"]:
            test_passed = False
            reasons.append(
                f"Extra metadata mismatch: expected '{fix['expected_extra']}', got '{actual.extra}'"
            )

        if fix.get("expected_error_substring"):
            substr = fix["expected_error_substring"]
            if not any(substr.lower() in err.lower() for err in actual.errors):
                test_passed = False
                reasons.append(
                    f"Expected error substring '{substr}' not found in actual errors: {actual.errors}"
                )

        status_str = "PASS" if test_passed else "FAIL"
        print(f"[{status_str}] {fix_id}: {desc}")
        if test_passed:
            passed_tests += 1
        else:
            failed_tests += 1
            msg = f"Fixture '{fix_id}' failed: " + "; ".join(reasons)
            failure_details.append(msg)
            print(f"       ERROR: {msg}")

    # Part 2: Validate Scoped Selected Entries in Actual Catalogue File
    print("\n--- [Part 2/2] Validating Scoped Entries in Actual Catalogue File ---")
    cat_path = Path(catalogue_file)
    if not cat_path.is_file():
        total_tests += 1
        failed_tests += 1
        msg = f"Catalogue file not found at '{catalogue_file}'"
        failure_details.append(msg)
        print(f"[FAIL] {msg}")
    else:
        scoped_results = parse_scoped_catalogue_file(cat_path, all_entries=False, check_network=False)
        print(f"Located {len(scoped_results)} scoped target entries in '{catalogue_file}':")

        for entry_spec in SELECTED_ENTRIES:
            total_tests += 1
            e_id = entry_spec["id"]
            e_title = entry_spec["title"]
            e_url = entry_spec["url"]
            e_line = entry_spec["expected_line"]

            matching_res = [r for r in scoped_results if r.line_number == e_line]
            if not matching_res:
                failed_tests += 1
                msg = f"Selected entry '{e_title}' not found at expected source line {e_line}"
                failure_details.append(msg)
                print(f"[FAIL] Line {e_line}: {msg}")
                continue

            res = matching_res[0]
            entry_passed = True
            entry_reasons: List[str] = []

            if not res.is_valid:
                entry_passed = False
                entry_reasons.append(f"Validation failed with errors: {res.errors}")
            if res.title != e_title:
                entry_passed = False
                entry_reasons.append(f"Title mismatch: expected '{e_title}', got '{res.title}'")
            if res.url != e_url:
                entry_passed = False
                entry_reasons.append(f"URL mismatch: expected '{e_url}', got '{res.url}'")
            if res.line_number != e_line:
                entry_passed = False
                entry_reasons.append(f"Line number mismatch: expected {e_line}, got {res.line_number}")

            if entry_passed:
                passed_tests += 1
                extra_info = f" (Extra: {res.extra})" if res.extra else ""
                print(f"[PASS] Line {res.line_number}: '{res.title}' -> {res.url}{extra_info}")
            else:
                failed_tests += 1
                msg = f"Entry '{e_title}' (line {e_line}) failed: " + "; ".join(entry_reasons)
                failure_details.append(msg)
                print(f"[FAIL] Line {e_line}: {msg}")

    # Deliberately simulate failure if requested
    if simulate_failure:
        total_tests += 1
        failed_tests += 1
        failure_details.append("Deliberately triggered simulated failure for verification")
        print("\n[SIMULATED] Deliberately triggered assertion failure as requested via --simulate-failure")

    # Summary
    print("\n" + "=" * 80)
    print(f"SELF-TEST SUMMARY: Total={total_tests}, Passed={passed_tests}, Failed={failed_tests}")
    print("=" * 80)

    if failed_tests > 0:
        print("\nFAILURES DETECTED:")
        for fd in failure_details:
            print(f"  * {fd}")
        return False

    print("\nALL SELF-TEST ASSERTIONS PASSED SUCCESSFULLY.")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="R10-T056: Offline course checker for courses/free-courses-zh.md"
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="courses/free-courses-zh.md",
        help="Path to catalogue file (default: courses/free-courses-zh.md)",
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
        "--fixtures-dir",
        default="work/R10-T056",
        help="Directory containing fixtures (default: work/R10-T056)",
    )
    parser.add_argument(
        "--all-entries",
        action="store_true",
        help="Validate all entries in the catalogue rather than strictly scoping to the 3 selected entries",
    )
    parser.add_argument(
        "--check-network",
        action="store_true",
        help="Optional network reachability check (never marks dead on single failure; retries up to 3 times)",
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
            fixtures_dir=args.fixtures_dir,
            simulate_failure=args.simulate_failure,
        )
        return 0 if success else 1

    # Standard execution: parse catalogue file
    try:
        results = parse_scoped_catalogue_file(
            file_path=args.file,
            all_entries=args.all_entries,
            check_network=args.check_network,
        )
    except Exception as exc:
        print(f"Error reading file '{args.file}': {exc}", file=sys.stderr)
        return 2

    if args.json:
        data = [r.to_dict() for r in results]
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        mode_str = "All entries" if args.all_entries else "Strictly scoped (3 selected entries)"
        print("=" * 80)
        print(f"R10-T056 Course Checker Results: {args.file}")
        print(f"Mode: {mode_str}")
        print("=" * 80)

        all_ok = True
        for r in results:
            status = "PASS" if r.is_valid else "FAIL"
            if not r.is_valid:
                all_ok = False
            extra_str = f" | Extra: {r.extra}" if r.extra else ""
            print(f"[{status}] Line {r.line_number}: [{r.title}]({r.url}){extra_str}")
            for err in r.errors:
                print(f"       ERROR: {err}")
            for warn in r.warnings:
                print(f"       WARN : {warn}")
            if r.network_checked:
                net_tag = "WARN" if r.network_warning else "INFO"
                print(f"       NET ({net_tag}): {r.network_message}")

        print("-" * 80)
        print(f"Total evaluated: {len(results)}, All Valid: {all_ok}")
        if not all_ok:
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
