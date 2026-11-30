#!/usr/bin/env python3
"""
R10-T057: Link Failure Classification Checker
Part of free-programming-books test suite.

Targeted Selected Entries (casts/free-podcasts-screencasts-tr.md):
1. codefiction: https://codefiction.tech (Line 10)
2. devPod: https://devpod.org (Line 11)
3. kodpod: https://kodpod.live (Line 12)

Failure Classifications:
1. HTTP 200 — success
2. HTTP 404 — missing resource
3. HTTP 403 — forbidden
4. HTTP 429 — rate limited
5. Timeout — request timed out
6. DNS failure — hostname resolution failed
7. HEAD 405 followed by GET 200 — success using GET fallback

Requirements:
- Python 3 standard library only.
- Scoped strictly to the selected entries in casts/free-podcasts-screencasts-tr.md.
- Preserves original source line numbers in reports.
- Implements HEAD request with automatic GET fallback on HTTP 405.
- Configurable timeout and low concurrency.
- Enforces repository policy: never remove entries automatically.
- Pure offline fixture-based self-testing (--self-test).
"""

from __future__ import annotations

import argparse
import dataclasses
import http.server
import json
import os
import re
import socket
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class Classification:
    HTTP_200 = "HTTP 200 — success"
    HTTP_404 = "HTTP 404 — missing resource"
    HTTP_403 = "HTTP 403 — forbidden"
    HTTP_429 = "HTTP 429 — rate limited"
    TIMEOUT = "Timeout — request timed out"
    DNS_FAILURE = "DNS failure — hostname resolution failed"
    HEAD_405_GET_200 = "HEAD 405 followed by GET 200 — success using GET fallback"
    OTHER_ERROR = "Other failure"


# Policy recommendations based on classification
RECOMMENDATIONS = {
    Classification.HTTP_200: "KEEP: Resource is accessible and verified.",
    Classification.HEAD_405_GET_200: "KEEP: Resource is accessible using GET fallback.",
    Classification.HTTP_403: "DO NOT REMOVE: Server is reachable but forbidden (HTTP 403). Often caused by bot protection or regional access controls. Repository policy forbids removing links due to access controls.",
    Classification.HTTP_429: "DO NOT REMOVE: Server returned rate limit (HTTP 429). Repository policy strictly prohibits removing entries due to temporary rate limiting.",
    Classification.TIMEOUT: "DO NOT REMOVE AUTOMATICALLY: Request timed out. May be temporary downtime, transient network congestion, or geo-latency. Automated removal is prohibited.",
    Classification.DNS_FAILURE: "DO NOT REMOVE AUTOMATICALLY: Hostname resolution failed. Requires manual confirmation across multiple external networks and DNS servers before considering removal.",
    Classification.HTTP_404: "MANUAL CONFIRMATION REQUIRED: Resource returned HTTP 404 Not Found. Never remove automatically; only recommend removal after manual confirmation of a genuinely missing resource and verifying no Wayback Machine archive exists.",
    Classification.OTHER_ERROR: "INVESTIGATE: Non-standard error occurred. Requires manual review; do not remove automatically.",
}


SELECTED_ENTRIES = [
    {
        "id": "codefiction",
        "title": "codefiction",
        "url": "https://codefiction.tech",
        "expected_line": 10,
        "match": lambda line: "codefiction.tech" in line,
    },
    {
        "id": "devpod",
        "title": "devPod",
        "url": "https://devpod.org",
        "expected_line": 11,
        "match": lambda line: "devpod.org" in line,
    },
    {
        "id": "kodpod",
        "title": "kodpod",
        "url": "https://kodpod.live",
        "expected_line": 12,
        "match": lambda line: "kodpod.live" in line,
    },
]


@dataclasses.dataclass
class LinkCheckResult:
    line_number: int
    raw_line: str
    title: str
    url: str
    classification: str
    status_code: Optional[int] = None
    method_used: str = "HEAD"
    detail: str = ""
    recommendation: str = ""
    duration_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "line_number": self.line_number,
            "raw_line": self.raw_line,
            "title": self.title,
            "url": self.url,
            "classification": self.classification,
            "status_code": self.status_code,
            "method_used": self.method_used,
            "detail": self.detail,
            "recommendation": self.recommendation,
            "duration_ms": round(self.duration_ms, 2),
        }


def classify_url(
    url: str,
    timeout: float = 5.0,
    user_agent: str = "Mozilla/5.0 (compatible; FreeProgrammingBooksChecker/1.0; +https://github.com/EbookFoundation/free-programming-books)",
) -> Tuple[str, Optional[int], str, str]:
    """
    Checks and classifies a URL.
    Returns: (classification, status_code, method_used, detail)
    """
    headers = {"User-Agent": user_agent}

    # Step 1: Initial HEAD request
    head_req = urllib.request.Request(url, headers=headers, method="HEAD")
    ssl_context = ssl.create_default_context()

    try:
        with urllib.request.urlopen(head_req, timeout=timeout, context=ssl_context) as resp:
            code = resp.status
            if code == 200:
                return (
                    Classification.HTTP_200,
                    code,
                    "HEAD",
                    f"HTTP {code} OK via HEAD request",
                )
            elif code == 404:
                return (
                    Classification.HTTP_404,
                    code,
                    "HEAD",
                    f"HTTP {code} Not Found via HEAD request",
                )
            elif code == 403:
                return (
                    Classification.HTTP_403,
                    code,
                    "HEAD",
                    f"HTTP {code} Forbidden via HEAD request",
                )
            elif code == 429:
                return (
                    Classification.HTTP_429,
                    code,
                    "HEAD",
                    f"HTTP {code} Rate Limited via HEAD request",
                )
            else:
                return (
                    Classification.HTTP_200 if (200 <= code < 400) else Classification.OTHER_ERROR,
                    code,
                    "HEAD",
                    f"HTTP {code} via HEAD request",
                )
    except urllib.error.HTTPError as http_err:
        code = http_err.code
        # Step 2: Try GET fallback if HEAD returns HTTP 405 Method Not Allowed
        if code == 405:
            get_req = urllib.request.Request(url, headers=headers, method="GET")
            try:
                with urllib.request.urlopen(get_req, timeout=timeout, context=ssl_context) as get_resp:
                    get_code = get_resp.status
                    if get_code == 200:
                        return (
                            Classification.HEAD_405_GET_200,
                            get_code,
                            "HEAD (405) -> GET (200)",
                            "HEAD returned 405 Method Not Allowed; fallback GET succeeded with HTTP 200",
                        )
                    elif get_code == 404:
                        return (
                            Classification.HTTP_404,
                            get_code,
                            "HEAD (405) -> GET (404)",
                            "HEAD returned 405; fallback GET returned HTTP 404",
                        )
                    elif get_code == 403:
                        return (
                            Classification.HTTP_403,
                            get_code,
                            "HEAD (405) -> GET (403)",
                            "HEAD returned 405; fallback GET returned HTTP 403",
                        )
                    elif get_code == 429:
                        return (
                            Classification.HTTP_429,
                            get_code,
                            "HEAD (405) -> GET (429)",
                            "HEAD returned 405; fallback GET returned HTTP 429",
                        )
                    else:
                        return (
                            Classification.HTTP_200 if (200 <= get_code < 400) else Classification.OTHER_ERROR,
                            get_code,
                            "HEAD (405) -> GET",
                            f"HEAD returned 405; fallback GET returned HTTP {get_code}",
                        )
            except urllib.error.HTTPError as get_err:
                get_code = get_err.code
                if get_code == 404:
                    return (
                        Classification.HTTP_404,
                        get_code,
                        "HEAD (405) -> GET (404)",
                        f"HEAD returned 405; fallback GET returned HTTP {get_code} Not Found",
                    )
                elif get_code == 403:
                    return (
                        Classification.HTTP_403,
                        get_code,
                        "HEAD (405) -> GET (403)",
                        f"HEAD returned 405; fallback GET returned HTTP {get_code} Forbidden",
                    )
                elif get_code == 429:
                    return (
                        Classification.HTTP_429,
                        get_code,
                        "HEAD (405) -> GET (429)",
                        f"HEAD returned 405; fallback GET returned HTTP {get_code} Rate Limited",
                    )
                else:
                    return (
                        Classification.OTHER_ERROR,
                        get_code,
                        "HEAD (405) -> GET",
                        f"HEAD returned 405; fallback GET returned HTTP {get_code} {get_err.reason}",
                    )
            except Exception as get_exc:
                return _classify_exception(get_exc, "HEAD (405) -> GET")

        elif code == 404:
            return (
                Classification.HTTP_404,
                code,
                "HEAD",
                f"HTTP {code} Not Found via HEAD request",
            )
        elif code == 403:
            return (
                Classification.HTTP_403,
                code,
                "HEAD",
                f"HTTP {code} Forbidden via HEAD request",
            )
        elif code == 429:
            return (
                Classification.HTTP_429,
                code,
                "HEAD",
                f"HTTP {code} Rate Limited via HEAD request",
            )
        else:
            return (
                Classification.OTHER_ERROR,
                code,
                "HEAD",
                f"HTTP {code} {http_err.reason} via HEAD request",
            )
    except Exception as exc:
        return _classify_exception(exc, "HEAD")


def _classify_exception(exc: Exception, method: str) -> Tuple[str, Optional[int], str, str]:
    """Classifies networking, socket, and DNS exceptions."""
    err_str = str(exc)
    err_lower = err_str.lower()

    # Check for DNS hostname resolution failure
    if isinstance(exc, socket.gaierror) or (
        isinstance(exc, urllib.error.URLError) and isinstance(exc.reason, socket.gaierror)
    ):
        return (
            Classification.DNS_FAILURE,
            None,
            method,
            f"DNS resolution failed: {exc}",
        )
    if "nodename nor servname" in err_lower or "name or service not known" in err_lower or "getaddrinfo failed" in err_lower:
        return (
            Classification.DNS_FAILURE,
            None,
            method,
            f"DNS resolution failed: {exc}",
        )

    # Check for Request Timeout
    if isinstance(exc, (socket.timeout, TimeoutError)) or (
        isinstance(exc, urllib.error.URLError)
        and (isinstance(exc.reason, (socket.timeout, TimeoutError)) or "timed out" in str(exc.reason).lower())
    ):
        return (
            Classification.TIMEOUT,
            None,
            method,
            f"Request timed out: {exc}",
        )
    if "timed out" in err_lower or "time out" in err_lower:
        return (
            Classification.TIMEOUT,
            None,
            method,
            f"Request timed out: {exc}",
        )

    # Other connection errors (connection reset, refused, SSL errors, etc.)
    return (
        Classification.OTHER_ERROR,
        None,
        method,
        f"Network connection error ({type(exc).__name__}): {exc}",
    )


def extract_markdown_link(line: str) -> Tuple[Optional[str], Optional[str]]:
    """Extracts [title](url) from a markdown list line."""
    m = re.search(r"\[([^\]]+)\]\(([^)]+)\)", line)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, None


def check_scoped_catalogue_file(
    file_path: str | Path,
    timeout: float = 5.0,
    all_entries: bool = False,
    offline_mode: bool = False,
) -> List[LinkCheckResult]:
    """
    Parses casts/free-podcasts-screencasts-tr.md.
    Strictly scopes checking to the three selected entries and preserves original line numbers.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Target catalogue file not found: {file_path}")

    with path.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    results: List[LinkCheckResult] = []

    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped.startswith("*"):
            continue

        title, url = extract_markdown_link(raw_line)
        if not title or not url:
            continue

        # If not all_entries, scope strictly to the 3 selected entries
        if not all_entries:
            matched = any(entry["match"](raw_line) for entry in SELECTED_ENTRIES)
            if not matched:
                continue

        t0 = time.time()
        if offline_mode:
            classification = "OFFLINE_AUDIT — parsing only"
            status_code = None
            method = "NONE"
            detail = "Parsed offline without sending network requests"
        else:
            classification, status_code, method, detail = classify_url(url, timeout=timeout)
        duration_ms = (time.time() - t0) * 1000

        recommendation = RECOMMENDATIONS.get(classification, "DO NOT REMOVE AUTOMATICALLY.")

        res = LinkCheckResult(
            line_number=idx,
            raw_line=raw_line.rstrip("\r\n"),
            title=title,
            url=url,
            classification=classification,
            status_code=status_code,
            method_used=method,
            detail=detail,
            recommendation=recommendation,
            duration_ms=duration_ms,
        )
        results.append(res)

    return results


# Offline HTTP Server for 100% Mock Testing
class MockHTTPRequestHandler(http.server.BaseHTTPRequestHandler):
    """Local mock server providing exact HTTP status codes and delay behaviors."""

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress standard logging to keep test output clean
        pass

    def do_HEAD(self) -> None:
        path = self.path
        if path == "/200":
            self.send_response(200)
            self.end_headers()
        elif path == "/404":
            self.send_response(404)
            self.end_headers()
        elif path == "/403":
            self.send_response(403)
            self.end_headers()
        elif path == "/429":
            self.send_response(429)
            self.end_headers()
        elif path == "/405_get_200":
            self.send_response(405)
            self.end_headers()
        elif path == "/timeout":
            time.sleep(0.6)  # Exceeds test timeout of 0.1s
            self.send_response(200)
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self) -> None:
        path = self.path
        if path == "/200":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"OK")
        elif path == "/404":
            self.send_response(404)
            self.end_headers()
        elif path == "/403":
            self.send_response(403)
            self.end_headers()
        elif path == "/429":
            self.send_response(429)
            self.end_headers()
        elif path == "/405_get_200":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Success via GET fallback")
        elif path == "/timeout":
            time.sleep(0.6)
            self.send_response(200)
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()


DEFAULT_FIXTURE_SPECS = [
    {
        "id": "fixture_http_200",
        "name": "HTTP 200 — success",
        "endpoint": "/200",
        "timeout": 2.0,
        "expected_classification": Classification.HTTP_200,
        "expected_code": 200,
        "description": "Standard accessible web resource returning HTTP 200 OK via HEAD.",
    },
    {
        "id": "fixture_http_404",
        "name": "HTTP 404 — missing resource",
        "endpoint": "/404",
        "timeout": 2.0,
        "expected_classification": Classification.HTTP_404,
        "expected_code": 404,
        "description": "Dead or moved web resource returning HTTP 404 Not Found.",
    },
    {
        "id": "fixture_http_403",
        "name": "HTTP 403 — forbidden",
        "endpoint": "/403",
        "timeout": 2.0,
        "expected_classification": Classification.HTTP_403,
        "expected_code": 403,
        "description": "Resource protected by anti-bot, WAF, or access controls returning HTTP 403 Forbidden.",
    },
    {
        "id": "fixture_http_429",
        "name": "HTTP 429 — rate limited",
        "endpoint": "/429",
        "timeout": 2.0,
        "expected_classification": Classification.HTTP_429,
        "expected_code": 429,
        "description": "Resource server applying rate limiting returning HTTP 429 Too Many Requests.",
    },
    {
        "id": "fixture_head_405_get_200",
        "name": "HEAD 405 followed by GET 200 — success using GET fallback",
        "endpoint": "/405_get_200",
        "timeout": 2.0,
        "expected_classification": Classification.HEAD_405_GET_200,
        "expected_code": 200,
        "description": "Server disallows HEAD requests with HTTP 405 but succeeds with HTTP 200 via fallback GET.",
    },
    {
        "id": "fixture_timeout",
        "name": "Timeout — request timed out",
        "endpoint": "/timeout",
        "timeout": 0.1,
        "expected_classification": Classification.TIMEOUT,
        "expected_code": None,
        "description": "Server latency or network packet drop exceeding the configured timeout threshold.",
    },
    {
        "id": "fixture_dns_failure",
        "name": "DNS failure — hostname resolution failed",
        "endpoint": "http://nonexistent-r10-t057-mock-domain.invalid",
        "timeout": 2.0,
        "expected_classification": Classification.DNS_FAILURE,
        "expected_code": None,
        "description": "Unregistered or non-resolvable domain causing getaddrinfo socket resolution failure.",
    },
]


def load_fixtures_manifest(fixtures_dir: str | Path = "work/R10-T057") -> List[Dict[str, Any]]:
    """Loads fixtures from work/R10-T057/fixtures.json if present, or uses default."""
    p = Path(fixtures_dir) / "fixtures.json"
    if p.is_file():
        try:
            with p.open("r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    return data
        except Exception:
            pass
    return DEFAULT_FIXTURE_SPECS


def run_self_test(
    catalogue_file: str = "casts/free-podcasts-screencasts-tr.md",
    fixtures_dir: str = "work/R10-T057",
    simulate_failure: bool = False,
) -> bool:
    """
    Executes offline self-test suite covering all 7 classifications.
    Uses local mock HTTP server and offline RFC 2606 reserved domains.
    Exits with status code 1 if any assertion fails, 0 if all pass.
    """
    print("=" * 80)
    print("RUNNING OFFLINE SELF-TEST SUITE: R10-T057 (Failure Classification)")
    print(f"Python Version: {sys.version.split()[0]}")
    print(f"Internet Access Required: NO (100% offline localhost & socket simulation)")
    print("=" * 80)

    # Start local mock server on loopback
    server = http.server.HTTPServer(("127.0.0.1", 0), MockHTTPRequestHandler)
    port = server.server_address[1]
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    base_url = f"http://127.0.0.1:{port}"

    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    failure_details: List[str] = []

    fixture_specs = load_fixtures_manifest(fixtures_dir)

    print("\n--- [Part 1/2] Evaluating 7 Core Classification Fixtures ---")
    try:
        for tc in fixture_specs:
            total_tests += 1
            tc_id = tc["id"]
            name = tc["name"]
            endpoint = tc.get("endpoint", "")
            if endpoint.startswith("http://") or endpoint.startswith("https://"):
                url = endpoint
            else:
                url = f"{base_url}{endpoint}"

            t_out = tc.get("timeout", 2.0)
            exp_class = tc["expected_classification"]
            exp_code = tc.get("expected_code")

            actual_class, actual_code, method, detail = classify_url(url, timeout=t_out)

            passed = True
            reasons = []

            if actual_class != exp_class:
                passed = False
                reasons.append(f"Classification mismatch: expected '{exp_class}', got '{actual_class}'")

            if exp_code is not None and actual_code != exp_code:
                passed = False
                reasons.append(f"Status code mismatch: expected {exp_code}, got {actual_code}")

            status_str = "PASS" if passed else "FAIL"
            print(f"[{status_str}] {tc_id}: {name}")
            if passed:
                passed_tests += 1
                print(f"       Result: {actual_class} (Code: {actual_code}, Method: {method})")
            else:
                failed_tests += 1
                msg = f"{tc_id} failed: " + "; ".join(reasons)
                failure_details.append(msg)
                print(f"       ERROR: {msg}")

    finally:
        server.shutdown()
        server.server_close()

    # Part 2: Validate Catalogue Parsing and Line Number Preservation
    print("\n--- [Part 2/2] Validating Scoped Catalogue Entries & Line Numbers ---")
    cat_path = Path(catalogue_file)
    if not cat_path.is_file():
        total_tests += 1
        failed_tests += 1
        msg = f"Catalogue file not found at '{catalogue_file}'"
        failure_details.append(msg)
        print(f"[FAIL] {msg}")
    else:
        results = check_scoped_catalogue_file(cat_path, offline_mode=True)
        print(f"Extracted {len(results)} scoped target entries from '{catalogue_file}':")

        for expected_spec in SELECTED_ENTRIES:
            total_tests += 1
            e_id = expected_spec["id"]
            e_title = expected_spec["title"]
            e_url = expected_spec["url"]
            e_line = expected_spec["expected_line"]

            matched = [r for r in results if r.line_number == e_line]
            if not matched:
                failed_tests += 1
                msg = f"Expected entry '{e_title}' not found at line {e_line}"
                failure_details.append(msg)
                print(f"[FAIL] Line {e_line}: {msg}")
                continue

            r = matched[0]
            passed = True
            reasons = []

            if r.title != e_title:
                passed = False
                reasons.append(f"Title mismatch: expected '{e_title}', got '{r.title}'")
            if r.url != e_url:
                passed = False
                reasons.append(f"URL mismatch: expected '{e_url}', got '{r.url}'")
            if r.line_number != e_line:
                passed = False
                reasons.append(f"Line number mismatch: expected {e_line}, got {r.line_number}")

            status_str = "PASS" if passed else "FAIL"
            if passed:
                passed_tests += 1
                print(f"[{status_str}] Line {r.line_number}: [{r.title}]({r.url}) successfully parsed and mapped")
            else:
                failed_tests += 1
                msg = f"Catalogue entry at line {e_line} failed: " + "; ".join(reasons)
                failure_details.append(msg)
                print(f"[{status_str}] Line {e_line}: {msg}")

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
        description="R10-T057: Link Failure Classification Checker for free-programming-books"
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="casts/free-podcasts-screencasts-tr.md",
        help="Path to markdown catalogue file (default: casts/free-podcasts-screencasts-tr.md)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run offline self-test suite covering all 7 classifications and exit",
    )
    parser.add_argument(
        "--simulate-failure",
        action="store_true",
        help="Deliberately trigger an assertion failure in self-test to verify non-zero exit code",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
        help="HTTP request timeout in seconds (default: 5.0)",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Run catalogue check offline (parsing only, skip live requests)",
    )
    parser.add_argument(
        "--all-entries",
        action="store_true",
        help="Check all entries in catalogue instead of strictly scoping to the 3 target entries",
    )
    parser.add_argument(
        "--fixtures-dir",
        default="work/R10-T057",
        help="Directory containing fixtures (default: work/R10-T057)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results in JSON format",
    )
    args = parser.parse_args()

    if args.self_test:
        success = run_self_test(
            catalogue_file=args.file,
            fixtures_dir=args.fixtures_dir,
            simulate_failure=args.simulate_failure,
        )
        return 0 if success else 1

    try:
        results = check_scoped_catalogue_file(
            file_path=args.file,
            timeout=args.timeout,
            all_entries=args.all_entries,
            offline_mode=args.offline,
        )
    except Exception as exc:
        print(f"Error checking file '{args.file}': {exc}", file=sys.stderr)
        return 2

    if args.json:
        data = [r.to_dict() for r in results]
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("=" * 80)
        print(f"R10-T057 Link Failure Classification Report: {args.file}")
        mode_str = "All entries" if args.all_entries else "Scoped (3 selected entries)"
        print(f"Mode: {mode_str} | Timeout: {args.timeout}s")
        print("=" * 80)

        for r in results:
            print(f"\n[Line {r.line_number}] {r.title}")
            print(f"  URL            : {r.url}")
            print(f"  Classification : {r.classification}")
            print(f"  Status Code    : {r.status_code if r.status_code is not None else 'N/A'}")
            print(f"  Method Used    : {r.method_used}")
            print(f"  Details        : {r.detail} ({r.duration_ms:.1f}ms)")
            print(f"  Policy Action  : {r.recommendation}")

        print("\n" + "-" * 80)
        print(f"Total Evaluated: {len(results)}")
        print("IMPORTANT REPOSITORY POLICY:")
        print("  * Never remove a catalogue entry automatically based on automated checker results.")
        print("  * Only recommend removal after manual confirmation of a genuinely missing resource.")
        print("-" * 80)

    return 0


if __name__ == "__main__":
    sys.exit(main())
