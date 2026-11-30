# R10-T060: Maintenance Workflow Checker and Scoped Report Generator

## 1. Checker Purpose

The `r10-t060.py` tool automates the scoped maintenance audit workflow for learning resources listed in `free-programming-books`. In strict compliance with repository policies (`docs/CONTRIBUTING.md`), this tool evaluates catalogue entries, preserves original source line numbers, captures before- and after-state metadata, records human maintainer verification decisions, and produces byte-for-byte deterministic reports. Automated link removals are strictly prohibited; any suggested modifications require explicit maintainer approval.

---

## 2. Selected Entries and Source Lines

Scoped to [`books/free-programming-books-th.md`](file:///Users/akshaykumarmodi/untitled%20folder%209/books/free-programming-books-th.md):

| # | Title | URL | Source Line | Section | Author |
|:---:|:---|:---|:---:|:---|:---|
| 1 | **Spark Internals** | `https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai` | **Line 15** | `### Apache Spark` (Line 13) | Lijie Xu, Bhuridech Sudsee |
| 2 | **บทเรียนภาษา C#** | `http://marcuscode.com/lang/csharp` | **Line 20** | `### <a id="csharp"></a>C\#` (Line 18) | MarcusCode |
| 3 | **AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ** | `https://github.com/eremes81/game-design-ai-practice-th` | **Line 25** | `### Game Development` (Line 23) | Minsoo Lee |

---

## 3. Report Structure

The generated maintenance report adheres strictly to the 10 required report sections:

1. **Header & Timestamp Policy**: Documents task identifier, audit scope, and reproducible timestamp convention.
2. **Resource Identification**: Selected target ID, title, and heading hierarchy.
3. **Source Line Tracking**: Original line index in the markdown catalogue file.
4. **BEFORE METADATA**: Raw markdown, catalogue title, initial URL, author, and section.
5. **OBSERVED**: Objective facts supported by network/provider evidence (HTTP status, redirect chains, accessibility, fact summary).
6. **MANUAL DECISION**: Human-confirmed maintainer decision, reviewer identity, timestamp, and review notes.
7. **RECOMMENDATION**: Suggested next editorial action (e.g., `RETAIN_ENTRY`, `UPGRADE_TO_HTTPS`, `RETAIN_FOR_MANUAL_REVIEW`).
8. **AFTER METADATA**: Target URL, status code, line index, and proposed updated markdown representation.
9. **Final Summary**: Audit counts, verified active resources, proposed upgrades, and zero-removal confirmation.

---

## 4. Observed Facts versus Recommendations

To maintain strict editorial integrity, the checker enforces an architectural separation between facts and opinions:
- **`OBSERVED`**: Factual, verifiable observations derived directly from authoritative endpoints (e.g., `HTTP 200 OK`, `HTTP 301 Redirect to https://marcuscode.com/lang/csharp`).
- **`MANUAL DECISION`**: Explicit maintainer verification confirming content validity and equivalence.
- **`RECOMMENDATION`**: Action proposals derived from repository policy (e.g., recommending an HTTPS scheme upgrade per `docs/CONTRIBUTING.md`). Recommendations are never presented as verified facts.

---

## 5. Deterministic Output Policy

To support reproducible offline builds and automated test suites, the tool normalizes dynamic time values to a fixed reproducible audit epoch:
```text
TIMESTAMP_POLICY: DETERMINISTIC_UTC (2026-11-30T16:35:00Z)
```
Running the report generator repeatedly against identical fixture inputs produces 100% byte-for-byte identical output files.

---

## 6. How to Run Self-Tests

Execute the offline fixture test suite (exercises all 11 required fixtures plus deterministic output validation):

```bash
# Run 100% offline self-test (exits with code 0)
python3 tools/course_checks/r10-t060.py --self-test

# Verify error handling and non-zero exit code (exits with code 1)
python3 tools/course_checks/r10-t060.py --self-test --simulate-failure
```

---

## 7. One-Command Scoped Report

Generate the complete maintenance report and save both Markdown and JSON artifacts under `work/R10-T060/`:

```bash
python3 tools/course_checks/r10-t060.py --report
```

Output locations:
- Markdown Report: [`work/R10-T060/maintenance_report.md`](file:///Users/akshaykumarmodi/untitled%20folder%209/work/R10-T060/maintenance_report.md)
- JSON Structured Data: [`work/R10-T060/maintenance_report.json`](file:///Users/akshaykumarmodi/untitled%20folder%209/work/R10-T060/maintenance_report.json)
