# R10-T060 Test Results: Maintenance Workflow Checker

## Execution Environment

- **Checker Tool**: `tools/course_checks/r10-t060.py`
- **Python Version**: 3.13.9 (standard library only)
- **Target File**: `books/free-programming-books-th.md`
- **Scoped Targets**:
  1. `Spark Internals` (Line 15)
  2. `บทเรียนภาษา C#` (Line 20)
  3. `AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ` (Line 25)
- **Offline Assurance**: 100% offline self-test execution; deterministic report generation without network reliance.

---

## Detailed Test Matrix

| # | Test Identifier | Input Description | Expected Outcome | Actual Outcome | Status |
|---|---|---|---|---|---|
| 1 | `fixture_01_all_three_valid_entries` | Full catalogue `books/free-programming-books-th.md` | All 3 entries identified at lines 15, 20, 25 | Lines 15, 20, 25 verified | **PASS** |
| 2 | `fixture_02_missing_selected_entry` | Catalogue missing 2 scoped targets | Detected 2 missing targets | Missing targets flagged properly | **PASS** |
| 3 | `fixture_03_malformed_markdown` | Markdown item with prohibited space between `]` and `(` | Malformed syntax detected | Detected prohibited space | **PASS** |
| 4 | `fixture_04_incorrect_url` | Entry with invalid URL scheme (`htt://...`) | Invalid scheme detected | Identified invalid scheme | **PASS** |
| 5 | `fixture_05_missing_source_line_number` | Entry record lacking line index | Missing line index flagged | Flagged unindexed entry | **PASS** |
| 6 | `fixture_06_verified_working_resource` | Entry returning HTTP 200 without redirect | `RETAIN_ENTRY` / `ACTIVE` | `RETAIN_ENTRY` / `ACTIVE` | **PASS** |
| 7 | `fixture_07_unverified_resource` | Resource with unconfirmed access status | `RETAIN_FOR_MANUAL_REVIEW` / `UNVERIFIED_PENDING_REVIEW` | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 8 | `fixture_08_resource_with_redirect` | Entry redirecting from HTTP to HTTPS | `UPGRADE_TO_HTTPS` / `NEEDS_HTTPS_UPDATE` | `UPGRADE_TO_HTTPS` / target upgraded | **PASS** |
| 9 | `fixture_09_temporary_request_failure` | Entry experiencing 503 outage | `RETAIN_FOR_MANUAL_REVIEW` (never `REMOVE_ENTRY`) | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 10 | `fixture_10_manual_decision_recorded` | Human maintainer approval attached | Decision recorded with maintainer identity | Decision and reviewer preserved | **PASS** |
| 11 | `fixture_11_before_after_comparison` | Metadata comparison before and after review | Line 20 preserved, URL updated from HTTP to HTTPS | Before and After matched | **PASS** |
| 12 | `deterministic_report_reproducibility` | Repeated report generation against identical records | Two runs produce byte-for-byte identical output | Verified byte-for-byte identical | **PASS** |
| 13 | `separation_of_facts_decisions_recommendations` | Output structure check for distinct sections | Contains separate OBSERVED, MANUAL DECISION, RECOMMENDATION | All sections distinctly formatted | **PASS** |

---

## Test Execution Summary

- **Total Assertions Tested**: 13
- **Passed**: 13
- **Failed**: 0
- **Success Rate**: 100%
- **Simulated Failure Test (`--simulate-failure`)**: Exited with returncode `1` (Deliberate failure handling confirmed).
