# Test Results: Task R10-T057 Link Failure Classification

This document records the inputs, expected results, actual results, and outcomes for each offline test fixture and the selected catalogue entries in `casts/free-podcasts-screencasts-tr.md`.

---

## 1. Offline Classification Fixtures (`work/R10-T057/`)

| # | Fixture ID | Test Description | Input Endpoint | Expected Classification | Actual Classification | Status Code | Test Status |
|---|---|---|---|---|---|:---:|:---:|
| 1 | `fixture_http_200` | HTTP 200 — success | `http://127.0.0.1:<port>/200` | `HTTP 200 — success` | `HTTP 200 — success` | 200 | **PASS** |
| 2 | `fixture_http_404` | HTTP 404 — missing resource | `http://127.0.0.1:<port>/404` | `HTTP 404 — missing resource` | `HTTP 404 — missing resource` | 404 | **PASS** |
| 3 | `fixture_http_403` | HTTP 403 — forbidden | `http://127.0.0.1:<port>/403` | `HTTP 403 — forbidden` | `HTTP 403 — forbidden` | 403 | **PASS** |
| 4 | `fixture_http_429` | HTTP 429 — rate limited | `http://127.0.0.1:<port>/429` | `HTTP 429 — rate limited` | `HTTP 429 — rate limited` | 429 | **PASS** |
| 5 | `fixture_head_405_get_200` | HEAD 405 followed by GET 200 | `http://127.0.0.1:<port>/405_get_200` | `HEAD 405 followed by GET 200 — success using GET fallback` | `HEAD 405 followed by GET 200 — success using GET fallback` | 200 | **PASS** |
| 6 | `fixture_timeout` | Timeout — request timed out | `http://127.0.0.1:<port>/timeout` | `Timeout — request timed out` | `Timeout — request timed out` | None | **PASS** |
| 7 | `fixture_dns_failure` | DNS failure — hostname resolution failed | `http://nonexistent-r10-t057-mock-domain.invalid` | `DNS failure — hostname resolution failed` | `DNS failure — hostname resolution failed` | None | **PASS** |

---

## 2. Scoped Catalogue Entries (`casts/free-podcasts-screencasts-tr.md`)

| Source Line | Entry Title | Target URL | Expected Mapping | Actual Result | Verification Status |
|:---:|---|---|---|---|:---:|
| **Line 10** | `codefiction` | `https://codefiction.tech` | Line 10 mapped | Successfully parsed at Line 10; URL matching | **PASS** |
| **Line 11** | `devPod` | `https://devpod.org` | Line 11 mapped | Successfully parsed at Line 11; URL matching | **PASS** |
| **Line 12** | `kodpod` | `https://kodpod.live` | Line 12 mapped | Successfully parsed at Line 12; URL matching | **PASS** |

---

## 3. Deliberately Failing Assertion Check

- **Command**: `python3 tools/course_checks/r10-t057.py --self-test --simulate-failure`
- **Expected Outcome**: Exits non-zero with exit code `1`.
- **Actual Outcome**: Exited with code `1`.
- **Status**: **PASS**
