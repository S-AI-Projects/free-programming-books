# R10-T058 Test Results: Ordering and Formatting Checker

## Test Suite Overview

- **Checker Tool**: `tools/course_checks/r10-t058.py`
- **Execution Environment**: Python 3.13.9, macOS (Darwin 24.3.0)
- **Target File**: `casts/free-podcasts-screencasts-uk.md`
- **Target Section**: `### Новини та розробка` (Line 6)
- **Offline Assurance**: 100% offline string and Markdown AST-like parsing; no network socket calls initiated.

---

## Detailed Test Matrix

| # | Test Name | Input Description | Expected Outcome | Actual Outcome | Status |
|---|---|---|---|---|---|
| 1 | `fixture_01_valid_dou_podcast` | Valid DOU Podcast list item formatted per guidelines | Valid Markdown list entry with line number, URL, and title preserved | Parsed as valid entry: `[DOU Podcast](https://soundcloud.com/doupodcast) (Podcast)` | **PASS** |
| 2 | `fixture_02_valid_potestym_v_prodi` | Valid "Потестим в проді" list item with Ukrainian Cyrillic characters | Valid Markdown list entry preserving Unicode characters and percent-encoded URL | Parsed as valid entry: `[Потестим в проді](https://podcasts.apple.com/ua/podcast/...) (Podcast)` | **PASS** |
| 3 | `fixture_03_malformed_entry` | Markdown link containing illegal space between `]` and `(` (`* [DOU Podcast] (...)`) | Checker detects formatting defect and flags malformed entry | Detected malformed link syntax: `Space between ']' and '(' is prohibited` | **PASS** |
| 4 | `fixture_04_incorrect_heading_hierarchy` | Section declared with `##` (Level 2) instead of `###` (Level 3) | Checker detects invalid heading level violation | Detected heading hierarchy defect: `Invalid heading level: expected 3 (###), found 2 (##)` | **PASS** |
| 5 | `fixture_05_incorrect_entry_ordering` | Section with Cyrillic entry (`Потестим в проді`) ordered before Latin entry (`DOU Podcast`) | Checker detects ordering violation per case-insensitive lexicographical sort rules | Detected alphabetical ordering defect: `'Потестим в проді' (Cyrillic) cannot precede 'DOU Podcast' (Latin)` | **PASS** |
| 6 | `fixture_06_valid_unicode_text` | Ukrainian Cyrillic text `Потестим в проді` parsed through parser | Original Cyrillic characters preserved with byte-for-byte exactness without Mojibake | Unicode verified identical: UTF-8 characters untouched | **PASS** |
| 7 | `fixture_07_valid_markdown_links_preserved` | Complex URL containing percent encoding, queries, and fragments | Exact URL string preserved without alteration or truncation | Link preserved exactly: `https://example.com/тест?cat=uk#ep1` | **PASS** |
| 8 | `catalogue_section_heading` | Line 6 of `casts/free-podcasts-screencasts-uk.md`: `### Новини та розробка` | Valid level 3 heading | Successfully parsed and validated level 3 heading at line 6 | **PASS** |
| 9 | `catalogue_entry_dou_podcast` | Line 8 of `casts/free-podcasts-screencasts-uk.md`: `* [DOU Podcast](https://soundcloud.com/doupodcast) (Podcast)` | Valid list entry at line 8 | Validated entry format, URL, and line 8 | **PASS** |
| 10 | `catalogue_entry_potestym_v_prodi` | Line 9 of `casts/free-podcasts-screencasts-uk.md`: `* [Потестим в проді](...) (Podcast)` | Valid list entry at line 9, correctly ordered after DOU Podcast | Validated entry format, Cyrillic Unicode preservation, line 9, and ordering | **PASS** |

---

## Test Execution Summary

- **Total Tests**: 10
- **Passed**: 10
- **Failed**: 0
- **Success Rate**: 100%
- **Simulated Failure Exit Code**: `1` (Verified exit status when deliberate failure injected)
