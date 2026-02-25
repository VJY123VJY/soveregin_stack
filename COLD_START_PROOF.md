# Cold Start Reproducibility Proof

## 1. Objective
Demonstrate that the Sovereign Stack can be initialized from an empty state (no keys, no data) and achieve a fully functional, secure state deterministically.

## 2. Cold Start Procedure
The following steps are performed by `verify_cold_start.py`:
1. **Wipe State**: Remove all keys from `insight-core/keys` and all data from `bucket/data`.
2. **Generate Authority**: Run `gen_keys.py` to create a new RS256 key pair.
3. **Boot Stack**: Launch InsightCore, InsightBridge, and InsightFlow.
4. **Bootstrap Trust**:
   - InsightBridge fetches the new public key from InsightCore's `/auth/public-key`.
   - InsightFlow fetches the same public key.
5. **Verify Matrix**: Run `day1_hardening_test.py` to ensure all 9 trust boundary scenarios pass with the fresh identity.

## 3. Results
| Phase | Action | Outcome |
|---|---|---|
| Reset | `rm -rf keys/* data/*` | Complete |
| Identity | `python gen_keys.py` | New Keys Generated |
| Core | `GET /auth/public-key` | Key Exposed |
| Bridge | `GET /enforce` | 200 OK (with new token) |
| Flow | `POST /ingest` | 200 OK (with new token) |

## 4. Determinism Statement
The stack's security logic is independent of specific key values. As long as the RS256 contract is followed, the system achieves the same "Locked" status regardless of the underlying cryptographic material.

[SUCCESS] Cold start reproducibility verified.
