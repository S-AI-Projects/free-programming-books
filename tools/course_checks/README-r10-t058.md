# Markdown Ordering and Formatting Checker (`r10-t058.py`)

## 1. Purpose of the Checker

The `tools/course_checks/r10-t058.py` tool validates Markdown syntax, heading hierarchy, whitespace rules, non-English Cyrillic Unicode preservation, and alphabetical entry ordering for Ukrainian podcasts in `free-programming-books`.

It adheres strictly to the rules defined in [`docs/CONTRIBUTING.md`](../../docs/CONTRIBUTING.md) and provides offline fixture testing to verify formatting and ordering enforcement.

---

## 2. Selected Catalogue File and Section

- **Target File**: `casts/free-podcasts-screencasts-uk.md`
- **Target Section**: `### Новини та розробка` (Line 6)

### Both Selected Entries

| # | Entry Title | Target URL | Format | Source Line |
|---|---|---|---|:---:|
| 1 | `DOU Podcast` | `https://soundcloud.com/doupodcast` | `(Podcast)` | Line 8 |
| 2 | `Потестим в проді` | `https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095` | `(Podcast)` | Line 9 |

Source line numbers are preserved in every check and report.

---

## 3. Markdown Syntax & Formatting Requirements

From `docs/CONTRIBUTING.md`:
1. **Bullet Markers**:
   - Every list entry must start with an asterisk and a single space: `* ` at column 0.
   - Using `- `, `+ `, or omitting the space (e.g. `*[Title]`) is strictly rejected.
2. **Link Syntax**:
   - Must use standard Markdown `[Title](URL)`.
   - Spaces between closing bracket and opening parenthesis are forbidden (`BAD: [Title] (URL)`).
   - Link title and URL must not be empty.
   - URL must use `http://` or `https://` (`https://` strongly preferred).
3. **Format Suffix**:
   - Must include a single space before the format tag: ` (Podcast)`.
   - `BAD: [Title](URL)(Podcast)` -> `GOOD: [Title](URL) (Podcast)`.
4. **Spacing**:
   - 2 blank lines between index/section and a new section heading.
   - 1 blank line between section heading and its first link.
   - 0 blank lines between list items.

---

## 4. Heading Hierarchy

From `docs/CONTRIBUTING.md`:
- Files begin with an `### Index`.
- Content sections **must** use level 3 headings (`### Section Name`).
- Subsections **must** use level 4 headings (`#### Subsection Name`).
- Level 1 (`#`) and Level 2 (`##`) headings are prohibited for content sections.
- Deeper levels (e.g. `#####`) and skipped heading levels are prohibited.

---

## 5. Ordering Rules

From `docs/CONTRIBUTING.md`:
- Entries within each section must follow alphabetical order.
- "When there are multiple titles beginning with the same letter order them by the second, and so on. For example: `aa` comes before `ab`."
- Sorting is case-insensitive.
- Mixed Latin and Cyrillic scripts: In standard character encoding and repository ordering, ASCII/Latin characters precede Cyrillic characters.
  - `DOU Podcast` (starts with Latin 'D') precedes `Потестим в проді` (starts with Cyrillic 'П').
  - The checker verifies that no subsequent entry precedes an earlier entry alphabetically.

---

## 6. Unicode Preservation & Link Integrity

- Ukrainian Cyrillic characters (`Потестим в проді`, `Новини та розробка`, `Асинхронний Python`, etc.) are preserved verbatim in UTF-8 without mangling or normalization loss.
- Complex URLs containing percent-encoded Cyrillic strings, query parameters, and fragments remain completely intact and uncorrupted.

---

## 7. How to Run the Checker

### Validate the Target Catalogue File
```bash
python3 tools/course_checks/r10-t058.py casts/free-podcasts-screencasts-uk.md
```

### JSON Output
```bash
python3 tools/course_checks/r10-t058.py --json
```

---

## 8. How to Run Offline Self-Tests

The self-test suite executes 100% offline and verifies all 7 test fixtures:

```bash
python3 tools/course_checks/r10-t058.py --self-test
```

### Verify Non-Zero Exit Code on Assertion Failure
```bash
python3 tools/course_checks/r10-t058.py --self-test --simulate-failure
echo "Exit code: $?"
```
The exit code will be `1`.
