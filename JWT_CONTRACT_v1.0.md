# JWT Security Contract v1.0

## Status: FROZEN
**Date:** 2026-02-25
**Version:** 1.0

## 1. Specification
| Parameter | Requirement |
|---|---|
| Algorithm | RS256 (Mandatory) |
| Issuer (`iss`) | `insight-core.sovereign.stack` |
| Audience (`aud`) | `sovereign-services` |
| Public Key Format | PEM (PKCS#8) |
| Key Rotation | Supported via `kid` header |

## 2. Immutable Rules
- No algorithm downgrade (e.g., HS256) will ever be accepted.
- Tokens without `exp`, `iss`, `aud`, or `sub` claims will be rejected.
- Signature validation must occur against a live key fetched from InsightCore.

## 3. Change Procedure
- Any change to this contract requires a version increment (v1.1 or v2.0).
- Deprecation of v1.0 requires a 30-day overlap with v1.1.
