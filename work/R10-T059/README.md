# R10-T059 Offline Fixtures and Verification Workspace

This directory contains test fixtures, execution logs, and official evidence for Task **R10-T059**: Access Requirements Checker.

## File Index

- `fixtures.json`: Machine-readable manifest of all 8 fixture test cases and expected outcomes.
- `official_evidence.json`: Full authoritative metadata and verification record for the target YouTube playlist (`Обектно ориентирано програмиране с PHP`).
- `test_results.md`: Complete test evaluation matrix comparing inputs, expected outputs, actual outputs, and pass/fail statuses.
- `test_execution.log`: Verbatim terminal transcript of self-test runs and catalogue validation.
- `test_execution.txt`: Copy of execution log for `.gitignore` resilience.
- `summary.md`: Assignment metadata and executive summary.

## Execution

Run the suite offline:
```bash
python3 tools/course_checks/r10-t059.py --self-test
```
