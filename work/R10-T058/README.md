# Task R10-T058: Markdown Ordering and Formatting

This directory contains offline test fixtures, validation results, and execution evidence for Task R10-T058.

## Target Scope
- File: `casts/free-podcasts-screencasts-uk.md`
- Section: `### Новини та розробка` (Line 6)
- Entries:
  - Line 8: `* [DOU Podcast](https://soundcloud.com/doupodcast) (Podcast)`
  - Line 9: `* [Потестим в проді](https://podcasts.apple.com/ua/podcast/%D0%BF%D0%BE%D1%82%D0%B5%D1%81%D1%82%D0%B8%D0%BC-%D0%B2-%D0%BF%D1%80%D0%BE%D0%B4%D1%96/id1528104095) (Podcast)`

## Fixture Test Coverage
1. `fixture_01_valid_dou_podcast.md`: Valid DOU Podcast entry.
2. `fixture_02_valid_potestym_v_prodi.md`: Valid Ukrainian Cyrillic entry.
3. `fixture_03_malformed_entry.md`: Space between `]` and `(` rejected with line number.
4. `fixture_04_incorrect_heading_hierarchy.md`: Level 2 `##` rejected.
5. `fixture_05_incorrect_entry_ordering.md`: Ordering inversion rejected.
6. `fixture_06_valid_unicode_text.md`: Valid Ukrainian text preserved.
7. `fixture_07_valid_markdown_links_preserved.md`: Percent-encoded links preserved.

## Run Self-Test
```bash
python3 tools/course_checks/r10-t058.py --self-test
```
