# Offline Course Entry Checker (`r10-t056.py`)

## 1. Purpose of the Checker

The `tools/course_checks/r10-t056.py` utility is a lightweight, reliable, offline-first parsing and validation tool created for the `free-programming-books` repository. It provides deterministic linting and validation of course entries in accordance with the repository's [contribution guidelines](../../docs/CONTRIBUTING.md).

It validates link syntax, URL structures, UTF-8 Chinese characters, query parameters, fragments, balanced parentheses, and author/platform annotations without requiring external network dependencies or third-party packages.

---

## 2. Scope of Validation

When run against `courses/free-courses-zh.md` in default mode, the checker strictly scopes its evaluation to three designated learning-resource entries while preserving their exact source line numbers.

The validator checks:
1. **Markdown List Row Formatting**:
   - Ensures entries start with a mandatory `* ` bullet at column 0.
   - Detects malformed bullets (such as `- `, `+ `, or missing spaces like `*[Title]`).
2. **Markdown Link Structure**:
   - Validates `[Title](URL)` syntax.
   - Forbids spaces between `]` and `(` (e.g. `[Title] (URL)` is strictly rejected).
   - Validates that link titles and target URLs are non-empty.
3. **URL Scheme and Host Validation**:
   - Strictly permits only `http://` and `https://` schemes (`https` preferred).
   - Prohibits non-web schemes such as `ftp://`, `javascript:`, or `file://`.
   - Requires non-empty host/domain names.
   - Supports Internationalized Domain Names (IDN) and Unicode domain characters.
   - Enforces repository policy against unauthorized URL shorteners (e.g. `bit.ly`, `tinyurl.com`, `t.co`, `youtu.be`).
   - Enforces repository policy against tracking parameters (`utm_source`, `utm_medium`, `fbclid`, etc.).
   - Recommends stripping trailing slashes on root domains per repository style rules.
4. **Encoding and Special Characters**:
   - Fully handles Chinese UTF-8 characters in titles and URL paths/queries.
   - Validates percent-encoding sequences (rejects malformed escapes like `%2` or `%ZZ`).
   - Properly balances nested parentheses within URLs (e.g. `https://zh.wikipedia.org/wiki/深度学习_(神经网络)`).
5. **Creator / Platform Metadata**:
   - Enforces the ` - ` (space-dash-space) delimiter before author or platform notes (e.g. ` - Microsoft (GitHub)`).

---

## 3. The Three Selected Catalogue Entries

The checker targets the following three entries in `courses/free-courses-zh.md`:

| # | Title | URL | Source Line | Section | Extra Notes |
|---|---|---|:---:|---|---|
| 1 | `freeCodeCamp` | `https://chinese.freecodecamp.org` | 13 | `### 0 - MOOC` | None |
| 2 | `初学者的生成式 AI .NET - 一门课程` | `https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh` | 18 | `### AI` | `Microsoft (GitHub)` |
| 3 | `动手学深度学习` | `https://zh.d2l.ai/index.html` | 19 | `### AI` | `d2lzh` |

All three entries are compliant with repository formatting rules.

---

## 4. Preservation of Source Line Numbers

Source line numbers are preserved by performing a line-by-line indexed stream read:
- The parser opens the file in UTF-8 mode and enumerates each row starting at index `1`.
- When filtering for scoped entries, each entry's 1-based line number is captured directly from its position in the original file.
- The `ValidationResult` object encapsulates `line_number` and retains it across all formatting checks, human-readable CLI outputs, JSON reports, and test assertions.

---

## 5. How to Run the Checker

### Prerequisites
- Python 3.8+ (uses standard library only; no `pip install` required).

### Basic Command (Scoped Catalogue Validation)
```bash
python3 tools/course_checks/r10-t056.py
```
Output:
```text
================================================================================
R10-T056 Course Checker Results: courses/free-courses-zh.md
Mode: Strictly scoped (3 selected entries)
================================================================================
[PASS] Line 13: [freeCodeCamp](https://chinese.freecodecamp.org)
[PASS] Line 18: [初学者的生成式 AI .NET - 一门课程](https://github.com/microsoft/Generative-AI-for-beginners-dotnet/tree/main/translations/zh) | Extra: Microsoft (GitHub)
[PASS] Line 19: [动手学深度学习](https://zh.d2l.ai/index.html) | Extra: d2lzh
--------------------------------------------------------------------------------
Total evaluated: 3, All Valid: True
```

### JSON Output
```bash
python3 tools/course_checks/r10-t056.py --json
```

### Validate All Entries in the File
```bash
python3 tools/course_checks/r10-t056.py --all-entries
```

### Optional Network Availability Check
```bash
python3 tools/course_checks/r10-t056.py --check-network
```

---

## 6. How to Run Offline Self-Tests

The self-test suite executes entirely offline without making any network requests. It validates 10 explicit test fixtures stored under `work/R10-T056/` and validates the target entries in `courses/free-courses-zh.md`.

### Run Self-Test Command
```bash
python3 tools/course_checks/r10-t056.py --self-test
```

### Verify Non-Zero Exit Code on Assertion Failure
To verify that an assertion failure causes a non-zero exit code:
```bash
python3 tools/course_checks/r10-t056.py --self-test --simulate-failure
echo "Exit code: $?"
```
The exit code will be `1`.

---

## 7. Fixture Coverage

The test suite covers 10 explicit positive and negative test cases located in `work/R10-T056/`:

| Fixture ID | Category | Description | Expected Result |
|---|---|---|:---:|
| `fixture_01_valid_freecodecamp` | Success | Valid freeCodeCamp entry | PASS |
| `fixture_02_valid_generative_ai_dotnet` | Success | Valid Microsoft Generative AI .NET entry | PASS |
| `fixture_03_valid_d2l` | Success | Valid 动手学深度学习 entry | PASS |
| `fixture_04_malformed_markdown_link` | Failure | Space between `]` and `(` | FAIL |
| `fixture_05_missing_url` | Failure | Empty `()` link target | FAIL |
| `fixture_06_invalid_url_scheme` | Failure | Unsupported `ftp://` scheme | FAIL |
| `fixture_07_unicode_url` | Success | Chinese characters in URL path and query | PASS |
| `fixture_08_query_and_fragment` | Success | Query parameters and anchor fragment | PASS |
| `fixture_09_url_with_parentheses` | Success | Balanced parentheses inside URL | PASS |
| `fixture_10_incorrect_resource_row` | Failure | Hyphen bullet `- ` instead of `* ` | FAIL |

---

## 8. Why Network Availability is Optional

1. **Deterministic CI/CD and Offline Environments**:
   - Formatting and syntax checks must run deterministically in hermetic offline environments, air-gapped test runners, and developer sandboxes without relying on internet access.
2. **Transient Network Failures**:
   - External servers may experience temporary DNS latency, intermittent CDN downtime, or regional routing disruptions. Marking a curated resource as dead due to a transient network blip causes unnecessary churn.
3. **Anti-Bot and Rate Limiting (403 / 429)**:
   - Many platforms (such as GitHub, Cloudflare-protected sites, or academic portals) reject automated HEAD/GET requests with HTTP 403 or HTTP 429 even when the page is fully accessible to human users in a browser.
4. **Repository Policy**:
   - In accordance with repository guidelines, resources must never be removed solely because of temporary HTTP errors, network timeouts, or rate limits.
   - Network availability is cleanly separated from format validation. When `--check-network` is explicitly enabled, it retries up to 3 times before recording an indeterminate status and never classifies an entry as dead based on a single failed HTTP request.
