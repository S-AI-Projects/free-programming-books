# R10-T058 Task Summary: Ordering and Formatting Checker

## Assignment Metadata

- **Student**: Akshay Kumar Modi
- **Student ID**: 2601010021
- **Task**: R10-T058 — Ordering and Formatting
- **Working Branch**: `student/2601010021`
- **Target Repository**: `https://github.com/akshaykumarmodi/free-programming-books`
- **PR Target**: `https://github.com/S-AI-Projects/free-programming-books` (PR #138)
- **Target File**: `casts/free-podcasts-screencasts-uk.md`
- **Target Section**: `### Новини та розробка` (Line 6)

---

## Selected Entries & Line Numbers

1. **DOU Podcast**
   - **Line Number**: 8
   - **Source Content**: `* [DOU Podcast](https://soundcloud.com/doupodcast) (Podcast)`
   - **URL**: `https://soundcloud.com/doupodcast`
   - **Format Tag**: `(Podcast)`

2. **Потестим в проді**
   - **Line Number**: 9
   - **Source Content**: `* [Потестим в проді](https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095) (Podcast)`
   - **URL**: `https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095`
   - **Format Tag**: `(Podcast)`

---

## Validation Rules Implemented

In strict adherence to `docs/CONTRIBUTING.md`:
1. **Heading Hierarchy**:
   - Section headings must be level 3 (`###`). Subsections must be level 4 (`####`).
   - `#` (H1) and `##` (H2) are strictly invalid within catalogue sections.
2. **List Syntax**:
   - Format: `* [Title](URL) (Format)`
   - Space between `]` and `(` is forbidden (e.g. `* [Title] (URL)`).
   - Format tag requires a single preceding space: ` (Podcast)` or ` (Screencast)`.
3. **Alphabetical Ordering Rules**:
   - Case-insensitive lexicographical sorting per Unicode code points.
   - Latin alphabet characters (`A-Z`, ASCII 65-90) precede Cyrillic script (`А-Я`, Unicode 1040-1071).
   - `DOU Podcast` starts with 'D' (`ord('D') == 68`) and correctly precedes `Потестим в проді` (`ord('П') == 1055`).
4. **Unicode & Link Preservation**:
   - Ukrainian Cyrillic characters are processed cleanly without mutation or encoding corruption.
   - Exact percent-encoded URL characters, query parameters, and fragments are preserved verbatim.
5. **No Destructive Action**:
   - The tool is strictly a validator; it does not rewrite or delete catalogue entries.

---

## Test Execution Results

- **Self-Test Command**: `python3 tools/course_checks/r10-t058.py --self-test`
- **Total Tests**: 10
- **Passed**: 10
- **Failed**: 0
- **Exit Code**: 0
- **Simulated Failure Test**: `python3 tools/course_checks/r10-t058.py --self-test --simulate-failure` (exits with code 1).
- **Catalogue Check**: `python3 tools/course_checks/r10-t058.py casts/free-podcasts-screencasts-uk.md` (validates section line 6, entry line 8, entry line 9 cleanly).
