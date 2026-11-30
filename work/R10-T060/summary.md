# R10-T060 Task Summary: Maintenance Workflow

## Coursework Metadata

- **Student**: Akshay Kumar Modi
- **Student ID**: 2601010021
- **Task**: R10-T060 — Maintenance Workflow (Task 5 of 5)
- **Working Branch**: `student/2601010021`
- **Target Repository**: `https://github.com/akshaykumarmodi/free-programming-books`
- **PR Target**: `https://github.com/S-AI-Projects/free-programming-books` (PR #138)
- **Target File**: `books/free-programming-books-th.md`

---

## Selected Entries & Source Line Numbers

1. **Spark Internals**
   - **Line Number**: 15
   - **Section**: `### Apache Spark` (Line 13)
   - **URL**: `https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai`
   - **Author**: Lijie Xu, Bhuridech Sudsee
   - **Status**: `ACTIVE` (`RETAIN_ENTRY`)

2. **บทเรียนภาษา C#**
   - **Line Number**: 20
   - **Section**: `### <a id="csharp"></a>C\#` (Line 18)
   - **URL**: `http://marcuscode.com/lang/csharp` -> Recommended: `https://marcuscode.com/lang/csharp`
   - **Author**: MarcusCode
   - **Status**: `NEEDS_HTTPS_UPDATE` (`UPGRADE_TO_HTTPS`)

3. **AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ**
   - **Line Number**: 25
   - **Section**: `### Game Development` (Line 23)
   - **URL**: `https://github.com/eremes81/game-design-ai-practice-th`
   - **Author**: Minsoo Lee
   - **Status**: `ACTIVE` (`RETAIN_ENTRY`)

---

## Key Maintenance Decisions & Findings

- **Separation of Concerns**:
  - `OBSERVED`: Verified endpoint responses (HTTP 200 for all three resources; HTTP 301/302 upgrade redirect for MarcusCode).
  - `MANUAL DECISION`: Human maintainer verified content equivalence on `https://marcuscode.com/lang/csharp`.
  - `RECOMMENDATION`: Upgrade MarcusCode link from `http://` to `https://` per `docs/CONTRIBUTING.md` ("always prefer a https link over a http one").
- **Zero Automated Removals**: No catalogue entries were deleted or removed.
- **Deterministic Timestamp**: Normalized to `DETERMINISTIC_UTC (2026-11-30T16:35:00Z)` ensuring reproducible offline audit runs.

---

## Test Execution Summary

- `python3 tools/course_checks/r10-t060.py --self-test` -> **13/13 PASSED** (Exit Code: 0)
- `python3 tools/course_checks/r10-t060.py --self-test --simulate-failure` -> **1 FAILED as simulated** (Exit Code: 1)
- `python3 tools/course_checks/r10-t060.py --report` -> **Report generated successfully** (Exit Code: 0)
