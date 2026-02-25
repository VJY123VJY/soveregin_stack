# Telemetry Integrity Contract v1.0

## Status: FROZEN
**Date:** 2026-02-25
**Version:** 1.0

## 1. Structure
All telemetry events MUST include:
- `decision_id`: Unique identifier for the decision.
- `origin`: The service name (must match JWT `sub` claim).
- `timestamp`: ISO8601 UTC string.

## 2. Security Guarantees
- **Authenticity**: Ingest strictly requires a valid RS256 token from `insight-core`.
- **Anti-Spoofing**: The `origin` field in the payload must match the `sub` claim in the bearer token.
- **Integrity**: Every ingested artifact is hashed and chained in the Bucket.

## 3. Storage Policy
- All events are persisted in a tamper-evident ledger.
- A hash of the payload is stored alongside the payload.
- Entry hashes are chained to prevent deletion or reordering.
