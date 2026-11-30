# R10-T059: Access Requirements Checker

## 1. Checker Purpose

The `r10-t059.py` tool provides offline-capable validation of access requirement claims for learning resources listed in `free-programming-books`. In strict compliance with `docs/CONTRIBUTING.md`, this tool verifies that courses and resources listed as free are genuinely accessible to students without undisclosed paywalls, mandatory authentication, or credential barriers, and that every access claim is substantiated by authoritative official evidence.

---

## 2. Selected Entry and Official Resource

- **Source Catalogue**: `courses/free-courses-bg.md`
- **Section**: `### PHP` (Line 6)
- **Source Line Number**: **Line 8**
- **Entry Title**: `Обектно ориентирано програмиране с PHP`
- **Official URL**: [https://www.youtube.com/playlist?list=PL1zMmEDXa_Z8uHtKAl-zSrBFDRNq8JDFG](https://www.youtube.com/playlist?list=PL1zMmEDXa_Z8uHtKAl-zSrBFDRNq8JDFG)
- **Author**: Иван Ванков (gatakka)

---

## 3. Access Classification Rules

The checker distinguishes six explicit access states:

1. **`FREE`**:
   - The resource is accessible to any user without authentication, registration, payment, or proprietary software environments.
   - Requires positive official evidence confirming public status and unrestricted playback.
2. **`LOGIN_REQUIRED`**:
   - Access to core learning material requires an active account authentication (e.g., OAuth, single sign-on, or platform login).
3. **`REGISTRATION_REQUIRED`**:
   - Access requires users to register or supply personal details/email before viewing, even if no monetary fee is charged.
4. **`PAYMENT_REQUIRED`**:
   - Content requires payment, purchase, ongoing subscription, rental fee, or paywall unlock.
5. **`ENVIRONMENT_REQUIRED`**:
   - Access requires a specific proprietary software platform, proprietary IDE, licensed operating system, or dedicated hardware device.
6. **`UNVERIFIED`**:
   - The access status cannot be authoritatively determined due to missing official evidence, unsubstantiated claims, conflicting data, or transient server/network unavailability.

---

## 4. Official Evidence Requirements

- **Strict Evidence Standard**: Access claims cannot be guessed or assumed from third-party commentary. Every claim must cite verifiable official provider evidence (e.g., official oEmbed API, platform metadata endpoint, official terms of service, or HTTP response headers).
- **Claim Rejection Policy**: Any access claim not corroborated by official evidence is rejected and defaulted to `UNVERIFIED`.
- **Zero Credential Storage Policy**: Under no circumstances does the checker accept, store, or serialize credentials, passwords, session cookies, or bearer tokens. The tool features an automated scanner that fails validation if sensitive auth data is detected.
- **Safe Retention Policy**: A single network or server failure (such as HTTP 500, 503, or connection timeout) **never** triggers automatic removal of a catalogue link. Transient errors result in `UNVERIFIED` with a recommendation of `RETAIN_FOR_MANUAL_REVIEW`.

---

## 5. Difference Between Free Access and Login Requirements

Per `docs/CONTRIBUTING.md`:
> *"A link to easily download a book is not always a link to a free book. Please only contribute free content... We do not accept links to pages that require working email addresses to obtain books, but we welcome listings that request them."*

- **Free Access (`FREE`)**: Anyone can view the materials anonymously and immediately in standard web software without giving personal credentials, email addresses, or payment information.
- **Login Required (`LOGIN_REQUIRED`)**: The materials are gated behind a sign-in screen. Even if an account can be created without financial cost, an account barrier violates the definition of directly open and free courseware.

---

## 6. UNVERIFIED Classification

`UNVERIFIED` is an explicit state indicating uncertainty. It is applied when:
1. No official evidence is provided to substantiate a claim.
2. The claim directly contradicts official provider metadata.
3. The host is unreachable during a check.

`UNVERIFIED` entries are flagged for manual editorial review and are **never** removed automatically.

---

## 7. How to Run Self-Tests

The tool includes a 100% offline self-test suite exercising all fixture scenarios:

```bash
# Execute standard offline self-test (all tests pass, exit code 0)
python3 tools/course_checks/r10-t059.py --self-test

# Verify error detection and non-zero exit code (exits with code 1)
python3 tools/course_checks/r10-t059.py --self-test --simulate-failure

# Validate actual catalogue file (courses/free-courses-bg.md)
python3 tools/course_checks/r10-t059.py courses/free-courses-bg.md

# Inspect results in JSON format
python3 tools/course_checks/r10-t059.py courses/free-courses-bg.md --json
```
