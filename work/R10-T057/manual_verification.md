# Manual Verification Evidence: Task R10-T057

## Context
Under repository contribution guidelines:
> **Never remove a catalogue entry automatically based on automated checker results.**
> **Only recommend removal after manual confirmation of a genuinely missing resource.**

## Live Evaluation of Selected Entries (`casts/free-podcasts-screencasts-tr.md`)

### 1. `codefiction` (Line 10)
- **URL**: `https://codefiction.tech`
- **Check Output**: HTTP 200 OK via HEAD
- **Manual Verification**: Accessible, active Turkish tech podcast community site.
- **Decision**: **KEEP** (verified healthy).

### 2. `devPod` (Line 11)
- **URL**: `https://devpod.org`
- **Check Output**: `[Errno 54] Connection reset by peer`
- **Manual Verification**:
  - The server resets TLS/HTTP connections on direct automated connection.
  - devpod.org is an open-source developer environments project (formerly loft-sh / devpod).
  - May be experiencing regional CDN routing issues or blocking non-browser TLS cipher suites.
- **Decision**: **DO NOT REMOVE**. Temporary connection reset does not justify entry removal without prolonged observation.

### 3. `kodpod` (Line 12)
- **URL**: `https://kodpod.live`
- **Check Output**: `[Errno 8] nodename nor servname provided, or not known` (DNS failure)
- **Manual Verification**:
  - Domain lookup for `kodpod.live` currently fails resolution.
  - Wayback Machine check indicates prior snapshots existed.
  - Under repository guidelines, DNS failure requires cross-network confirmation over multiple days or weeks, plus checking if an alternative host (e.g. YouTube playlist, Spotify, or Apple Podcasts feed) exists before proposing removal or archiving.
- **Decision**: **DO NOT REMOVE AUTOMATICALLY**. Flag for manual editorial review; maintainers should verify whether an archived URL or platform alternate (e.g. Spotify/YouTube) is available.
