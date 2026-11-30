# Link Failure Classification Checker (`r10-t057.py`)

## 1. Purpose of the Checker

The `tools/course_checks/r10-t057.py` tool is an offline and online link-checking utility created for the `free-programming-books` repository to classify link health and distinguish different categories of failures.

Automated link linters often naively treat any non-200 HTTP code or timeout as a "dead link". This checker provides nuanced status classification according to repository contribution guidelines, specifically separating genuine missing resources from rate limits, anti-bot access blocks, server-side HEAD restrictions, and transient network or DNS issues.

---

## 2. Selected Catalogue Entries

The checker targets three learning resources in `casts/free-podcasts-screencasts-tr.md` under section `### Dil Bağımsız`:

| # | Title | URL | Source Line | Format |
|---|---|---|:---:|---|
| 1 | `codefiction` | `https://codefiction.tech` | Line 10 | `(podcast)` |
| 2 | `devPod` | `https://devpod.org` | Line 11 | `(screencast)` |
| 3 | `kodpod` | `https://kodpod.live` | Line 12 | `(podcast)` |

Original source line numbers are strictly preserved in reports and test assertions.

---

## 3. Failure Classification Rules

The checker distinguishes the following seven distinct states:

1. **`HTTP 200 — success`**:
   The resource responded with HTTP 200 OK to a HEAD request. The link is healthy and accessible.
2. **`HTTP 404 — missing resource`**:
   The endpoint returned HTTP 404 Not Found. Indicates the target URL path or page is missing on the server.
3. **`HTTP 403 — forbidden`**:
   The server returned HTTP 403 Forbidden. This is commonly triggered by Web Application Firewalls (Cloudflare, AWS WAF, etc.) or bot-mitigation mechanisms when automated crawlers connect without browser cookies.
4. **`HTTP 429 — rate limited`**:
   The server returned HTTP 429 Too Many Requests. The server is alive, but temporary request rate limits have been exceeded.
5. **`Timeout — request timed out`**:
   The request exceeded the configured timeout threshold (default: 5.0 seconds). This indicates high network latency, intermittent server congestion, or packet drop.
6. **`DNS failure — hostname resolution failed`**:
   Hostname lookup via `socket.getaddrinfo` failed (`socket.gaierror`). The domain may be expired, misconfigured, or temporarily unresolvable from the local DNS resolver.
7. **`HEAD 405 followed by GET 200 — success using GET fallback`**:
   The web server explicitly disallows HTTP HEAD requests (`405 Method Not Allowed`) but succeeds with HTTP 200 OK when a fallback GET request is sent.

---

## 4. HEAD to GET Fallback Mechanism

Many modern web servers, CDNs, and single-page application hosts intentionally block or disallow `HEAD` requests to reduce abuse or because route handlers are only configured for `GET`:
- When an initial `HEAD` request returns `HTTP 405 Method Not Allowed`, the checker automatically initiates a fallback `GET` request with identical headers.
- If the `GET` request succeeds with `HTTP 200 OK`, the link is classified as `HEAD 405 followed by GET 200 — success using GET fallback`.
- This prevents healthy web resources from being erroneously flagged as broken.

---

## 5. Timeout & DNS Handling

- **Configurable Timeout**: The tool provides a `--timeout <seconds>` flag (default 5.0s) to adapt to different network environments.
- **Low Concurrency**: Links are checked sequentially to avoid triggering server rate limits or false-positive connection resets.
- **DNS Resolution Errors**: DNS failures are isolated and distinguished from generic socket errors using `socket.gaierror` inspection and OS-independent error code mapping.

---

## 6. How to Run the Checker

### Basic Execution (Check Selected Catalogue Entries)
```bash
python3 tools/course_checks/r10-t057.py
```

### JSON Output
```bash
python3 tools/course_checks/r10-t057.py --json
```

### Configurable Timeout
```bash
python3 tools/course_checks/r10-t057.py --timeout 10.0
```

### Offline Inspection Mode (Parsing & Mapping without Network)
```bash
python3 tools/course_checks/r10-t057.py --offline
```

---

## 7. How to Run Offline Self-Tests

The self-test suite executes 100% offline without requiring internet access. It spawns a local mock HTTP server on `127.0.0.1` and uses RFC 2606 reserved domains (`.invalid`) to verify all 7 classifications:

```bash
python3 tools/course_checks/r10-t057.py --self-test
```

### Verify Non-Zero Exit Code on Assertion Failure
```bash
python3 tools/course_checks/r10-t057.py --self-test --simulate-failure
echo "Exit code: $?"
```
The exit code will be `1`.

---

## 8. Why Automated Failures Must Not Cause Automatic Removal

Repository policy strictly dictates:
> **Never remove a catalogue entry automatically based solely on automated link checks.**

Key reasons:
1. **Anti-Bot & Rate Limiting (403 / 429)**: Sites like Cloudflare, Medium, and academic portals block automated CLI requests but load perfectly in web browsers.
2. **Transient Network & Latency Issues**: Temporary routing failures, localized ISP outages, and server maintenance cause temporary timeouts that recover within hours.
3. **DNS Propagation Delays**: DNS glitches can temporarily affect lookup resolution without the resource being deleted.
4. **Wayback Machine & Relocated Content**: Even when a resource returns 404, repository rules require checking for a replacement URL or an *Internet Archive Wayback Machine* snapshot (`(archived)`) before removing the entry.
5. **Manual Confirmation Requirement**: Removal is a human editorial decision that requires verification across multiple networks and browsers.
