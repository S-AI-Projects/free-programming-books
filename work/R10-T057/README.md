# Link Failure Classification Documentation: Task R10-T057

This directory contains the offline test suite, test fixtures, execution logs, and evidence for Task R10-T057.

## Overview
- **Tool**: `tools/course_checks/r10-t057.py`
- **Target File**: `casts/free-podcasts-screencasts-tr.md`
- **Target Entries**:
  - Line 10: `* [codefiction](https://codefiction.tech) (podcast)`
  - Line 11: `* [devPod](https://devpod.org) (screencast)`
  - Line 12: `* [kodpod](https://kodpod.live) (podcast)`

## Tested Classifications
1. `HTTP 200 — success`
2. `HTTP 404 — missing resource`
3. `HTTP 403 — forbidden`
4. `HTTP 429 — rate limited`
5. `Timeout — request timed out`
6. `DNS failure — hostname resolution failed`
7. `HEAD 405 followed by GET 200 — success using GET fallback`

## Offline Test Execution
```bash
python3 tools/course_checks/r10-t057.py --self-test
```
Exits `0` on success, `1` on failure.
