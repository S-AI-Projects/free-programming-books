# R10-T059 Test Results: Access Requirements Checker

## Execution Environment

- **Checker**: `tools/course_checks/r10-t059.py`
- **Python Version**: 3.13.9 (standard library only)
- **Target File**: `courses/free-courses-bg.md`
- **Selected Entry**: `Обектно ориентирано програмиране с PHP` (Line 8)
- **Official URL**: `https://www.youtube.com/playlist?list=PL1zMmEDXa_Z8uHtKAl-zSrBFDRNq8JDFG`
- **Offline Assurance**: 100% offline self-test execution; no live network sockets opened during testing.

---

## Detailed Test Matrix

| # | Test Identifier | Input Description | Claimed | Expected Classification | Actual Classification | Action Recommendation | Status |
|---|---|---|---|---|---|---|---|
| 1 | `fixture_01_public_free` | Public resource with official evidence confirming unrestricted playback | `FREE` | `FREE` | `FREE` | `RETAIN_ENTRY` | **PASS** |
| 2 | `fixture_02_login_required` | Resource requiring account authentication backed by provider metadata | `LOGIN_REQUIRED` | `LOGIN_REQUIRED` | `LOGIN_REQUIRED` | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 3 | `fixture_03_registration_required` | Resource requiring mandatory account/email registration | `REGISTRATION_REQUIRED` | `REGISTRATION_REQUIRED` | `REGISTRATION_REQUIRED` | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 4 | `fixture_04_payment_required` | Paid resource with fee or subscription paywall | `PAYMENT_REQUIRED` | `PAYMENT_REQUIRED` | `PAYMENT_REQUIRED` | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 5 | `fixture_05_environment_required` | Resource requiring specialized or proprietary software environment | `ENVIRONMENT_REQUIRED` | `ENVIRONMENT_REQUIRED` | `ENVIRONMENT_REQUIRED` | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 6 | `fixture_06_unavailable_inaccessible` | Transient server error (HTTP 504 Gateway Timeout) | `FREE` | `UNVERIFIED` | `UNVERIFIED` | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 7 | `fixture_07_missing_official_evidence` | Unsubstantiated access claim without official evidence | `FREE` | `UNVERIFIED` | `UNVERIFIED` | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 8 | `fixture_08_line_number_preservation` | Parser line tracking in `courses/free-courses-bg.md` | N/A | Line 8 preserved | Line 8 preserved | N/A | **PASS** |
| 9 | `security_check_no_credentials_stored` | Attempt to pass evidence with stored session token/password | `FREE` | Rejected / Flagged | Detected & rejected | `RETAIN_FOR_MANUAL_REVIEW` | **PASS** |
| 10 | `target_entry_official_youtube_validation` | Real official YouTube oEmbed metadata for target entry | `FREE` | `FREE` | `FREE` | `RETAIN_ENTRY` | **PASS** |
| 11 | `catalogue_target_entry_found` | File scanner locating target entry in catalogue | N/A | Found | Found | N/A | **PASS** |
| 12 | `catalogue_entry_line_8_verified` | Live verification of entry line 8 from actual catalogue | `FREE` | `FREE` | `FREE` | `RETAIN_ENTRY` | **PASS** |

---

## Test Execution Summary

- **Total Assertions Tested**: 12
- **Passed**: 12
- **Failed**: 0
- **Success Rate**: 100%
- **Simulated Failure Test (`--simulate-failure`)**: Exited with returncode `1` (Verified deliberate failure triggers exit 1).
