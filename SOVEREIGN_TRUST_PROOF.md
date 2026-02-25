# Sovereign Trust Proof

## 1. Trust Boundary Diagram
```mermaid
graph TD
    A[InsightCore] -- "1. Issue JWT (RS256)" --> B[InsightBridge]
    A -- "2. Expose Public Key" --> B
    A -- "1. Issue JWT (RS256)" --> C[InsightFlow]
    A -- "2. Expose Public Key" --> C
    B -- "3. Validated Request" --> D[Restricted Resource]
    C -- "4. Signed Telemetry" --> E[Bucket Storage]
    E -- "5. Hash Chain" --> E
```

## 2. Key Validation Path
1. **Generation**: `InsightCore` generates RSA-2048 key pair on cold start.
2. **Exposure**: Public key is exposed via `/auth/public-key` (PEM) and `/auth/jwks` (JSON).
3. **Retrieval**: `InsightBridge` & `InsightFlow` fetch the public key out-of-band or at startup.
4. **Validation**: Every request is validated using `jwt.decode` with the following rigid constraints:
   - `algorithms=["RS256"]` (Strictly enforced)
   - `issuer="insight-core.sovereign.stack"`
   - `audience="sovereign-services"`
   - Requirement of `exp`, `iat`, `sub`, `iss`, `aud` claims.

## 3. Failure Behavior Summary
| Failure Mode | Behavior | Observability |
|---|---|---|
| Core Offline | Fail-Closed | 503 Service Unavailable |
| Invalid Signature | Fail-Closed | 401 Unauthorized |
| Algorithm Downgrade | Fail-Closed | 401 Unauthorized (Illegal Alg) |
| Identity Mismatch | Fail-Closed | 403 Forbidden |
| Ledger Tamper | Audit Alert | `verify_integrity()` returns False |

## 4. Determinism Statement
The Sovereign Stack is architected such that security outcomes are purely a function of cryptographic proofs and contract compliance. Given identical inputs (valid keys and tokens), the stack will produce identical enforcement decisions across any environment.

## 5. Known Limitations
- **Key Rotation Latency**: Services cache the public key for 1 hour. Immediate key revocation requires a service restart or cache flush.
- **Local Namespace**: Currently assumes all services reside on `localhost`. Production deployment requires managed DNS and TLS.
- **Single Authority**: Relies on a single InsightCore instance. Future iterations will support distributed trust via multiple signers.

---
**Certification**: This stack enforces policy under explicit, cryptographically verifiable, tamper-evident trust boundaries.
**Status**: SOVEREIGN CERTIFIED
**Date**: 2026-02-25
