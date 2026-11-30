# R10-T060 Scoped Maintenance Report

- **Task ID**: R10-T060 — Maintenance Workflow
- **Timestamp Policy**: DETERMINISTIC_UTC (2026-11-30T16:35:00Z)
- **Target File**: `books/free-programming-books-th.md`
- **Scoped Entries**: 3 resources evaluated
- **Policy Note**: Automated link removals are strictly prohibited; all modifications require manual maintainer confirmation.

---

## Resource 1: Spark Internals

- **Target ID**: `spark_internals`
- **Original Source Line**: **Line 15**
- **Section Heading**: `### Apache Spark`

### 1. BEFORE METADATA
- **Title**: Spark Internals
- **URL**: https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai
- **Author**: Lijie Xu, Bhuridech Sudsee
- **Raw Markdown**: `* [Spark Internals](https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai) - Lijie Xu, Bhuridech Sudsee`

### 2. OBSERVED (Verified Facts Supported by Evidence)
- **HTTP Status**: 200
- **Final URL**: https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai
- **Redirect Detected**: False
- **Resource Accessible**: True
- **Evidence Source**: Official GitHub Repository HTTP Endpoint
- **Fact Summary**: Repository tree is publicly available over HTTPS with HTTP 200 OK.

### 3. MANUAL DECISION (Human-Confirmed)
- **Decision Status**: `CONFIRMED_ACTIVE`
- **Decision By**: Maintainer (Human Verification)
- **Recorded At**: `2026-11-30T16:35:00Z`
- **Notes**: Confirmed resource is active, relevant, and freely accessible per guidelines.

### 4. RECOMMENDATION (Suggested Next Action)
- **Action**: `RETAIN_ENTRY`
- **Rationale**: Resource is active, free, and correctly formatted. Retain unchanged.

### 5. AFTER METADATA
- **Line Number**: 15
- **Title**: Spark Internals
- **Current URL**: https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai
- **Target URL**: https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai
- **Status**: `ACTIVE`
- **Proposed Markdown**: `* [Spark Internals](https://github.com/JerryLead/SparkInternals/tree/HEAD/markdown/thai) - Lijie Xu, Bhuridech Sudsee`

---

## Resource 2: บทเรียนภาษา C#

- **Target ID**: `csharp_lesson`
- **Original Source Line**: **Line 20**
- **Section Heading**: `### <a id="csharp"></a>C\#`

### 1. BEFORE METADATA
- **Title**: บทเรียนภาษา C#
- **URL**: http://marcuscode.com/lang/csharp
- **Author**: MarcusCode
- **Raw Markdown**: `* [บทเรียนภาษา C#](http://marcuscode.com/lang/csharp) - MarcusCode`

### 2. OBSERVED (Verified Facts Supported by Evidence)
- **HTTP Status**: 200
- **Final URL**: https://marcuscode.com/lang/csharp
- **Redirect Detected**: True
- **Redirect Chain**: http://marcuscode.com/lang/csharp -> https://marcuscode.com/lang/csharp
- **Resource Accessible**: True
- **Evidence Source**: Official MarcusCode Server Response Headers
- **Fact Summary**: HTTP request redirects with 301/302 to HTTPS counterpart (https://marcuscode.com/lang/csharp) and serves HTTP 200 OK.

### 3. MANUAL DECISION (Human-Confirmed)
- **Decision Status**: `UPGRADE_HTTPS_APPROVED`
- **Decision By**: Maintainer (Human Verification)
- **Recorded At**: `2026-11-30T16:35:00Z`
- **Notes**: Confirmed that https://marcuscode.com/lang/csharp hosts the exact identical C# tutorial securely. Approving URL scheme upgrade per docs/CONTRIBUTING.md.

### 4. RECOMMENDATION (Suggested Next Action)
- **Action**: `UPGRADE_TO_HTTPS`
- **Rationale**: docs/CONTRIBUTING.md explicitly mandates: 'always prefer a https link over a http one -- as long as they are on the same domain and serve the same content'. Host transparently upgrades to HTTPS.

### 5. AFTER METADATA
- **Line Number**: 20
- **Title**: บทเรียนภาษา C#
- **Current URL**: http://marcuscode.com/lang/csharp
- **Target URL**: https://marcuscode.com/lang/csharp
- **Status**: `NEEDS_HTTPS_UPDATE`
- **Proposed Markdown**: `* [บทเรียนภาษา C#](https://marcuscode.com/lang/csharp) - MarcusCode`

---

## Resource 3: AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ

- **Target ID**: `game_design_ai`
- **Original Source Line**: **Line 25**
- **Section Heading**: `### Game Development`

### 1. BEFORE METADATA
- **Title**: AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ
- **URL**: https://github.com/eremes81/game-design-ai-practice-th
- **Author**: Minsoo Lee
- **Raw Markdown**: `* [AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ](https://github.com/eremes81/game-design-ai-practice-th) - Minsoo Lee`

### 2. OBSERVED (Verified Facts Supported by Evidence)
- **HTTP Status**: 200
- **Final URL**: https://github.com/eremes81/game-design-ai-practice-th
- **Redirect Detected**: False
- **Resource Accessible**: True
- **Evidence Source**: Official GitHub Repository HTTP Endpoint
- **Fact Summary**: Repository is publicly accessible over HTTPS with HTTP 200 OK.

### 3. MANUAL DECISION (Human-Confirmed)
- **Decision Status**: `CONFIRMED_ACTIVE`
- **Decision By**: Maintainer (Human Verification)
- **Recorded At**: `2026-11-30T16:35:00Z`
- **Notes**: Confirmed resource is active, relevant, and freely accessible per guidelines.

### 4. RECOMMENDATION (Suggested Next Action)
- **Action**: `RETAIN_ENTRY`
- **Rationale**: Resource is active, free, and correctly formatted. Retain unchanged.

### 5. AFTER METADATA
- **Line Number**: 25
- **Title**: AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ
- **Current URL**: https://github.com/eremes81/game-design-ai-practice-th
- **Target URL**: https://github.com/eremes81/game-design-ai-practice-th
- **Status**: `ACTIVE`
- **Proposed Markdown**: `* [AI และ Claude Code สำหรับงานออกแบบเกมในทางปฏิบัติ](https://github.com/eremes81/game-design-ai-practice-th) - Minsoo Lee`

---

## Final Summary

- **Total Resources Scoped**: 3
- **Active Verified Resources**: 3
- **Recommended HTTPS Upgrades**: 1
- **Automated Removals**: 0 (zero automated deletions performed)
- **Audit Verdict**: All 3 resources are verified operational; Entry 2 is recommended for HTTPS scheme upgrade.
