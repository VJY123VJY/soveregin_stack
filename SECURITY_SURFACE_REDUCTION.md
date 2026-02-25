# Security Surface Reduction Report

## 1. Action Taken
The following measures were implemented to reduce the attack surface of the Sovereign Stack:

### A. Endpoint Hardening
- **Removed Debug Routes**: All `dump_headers` or `test_auth` endpoints used during initial development have been purged.
- **REST Method Restriction**: Bridges now only accept `GET /enforce`, and Flow only accepts `POST /ingest` and `GET /verify`.
- **Minimized Core API**: InsightCore only exposes `/auth/token`, `/auth/public-key`, and `/auth/jwks`.

### B. Logic Cleanup
- **No Insecure Defaults**: The system defaults to "Fail-Closed". If Core is unreachable or a token is malformed, access is denied.
- **Strict Validation**: Algorithm downgrade protection is hardcoded (`RS256` only).

## 2. Confirmation Matrix
| Endpoint | Service | Status | Justification |
|---|---|---|---|
| `/auth/token` | Core | ENABLED | Critical for identity issuance. |
| `/auth/public-key`| Core | ENABLED | Critical for verification. |
| `/enforce` | Bridge | ENABLED | Primary security boundary. |
| `/ingest` | Flow | ENABLED | Telemetry ingestion. |
| `/verify` | Flow | ENABLED | Integrity auditing. |
| `/*` (Other) | All | DISABLED | 404/Method Not Allowed. |

## 3. Residual Risk
The primary remaining surface is the HTTP listener itself. Future hardening should involve mTLS for all inter-service communication.
