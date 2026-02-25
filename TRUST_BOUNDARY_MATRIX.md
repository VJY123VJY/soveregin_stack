# Trust Boundary Verification Matrix

| Scenario ID | Bounday | Failure Injection | Expected Outcome | Actual Outcome | Status |
|---|---|---|---|---|---|
| TB-001 | Bridge/Core | Valid RS256 Token | Access Allowed | Access Allowed | PASSED |
| TB-002 | Bridge/Core | Algorithm Downgrade (HS256) | 401 Unauthorized | 401 Unauthorized | PASSED |
| TB-003 | Bridge/Core | Wrong Issuer | 401 Unauthorized | 401 Unauthorized | PASSED |
| TB-004 | Bridge/Core | Wrong Public Key | 401 Unauthorized | 401 Unauthorized | PASSED |
| TB-005 | Bridge/Core | Expired Token | 401 Unauthorized | 401 Unauthorized | PASSED |
| TB-006 | Bridge/Core | Missing Audience | 401 Unauthorized | 401 Unauthorized | PASSED |
| TB-007 | Flow/Core | Identity Spoofing (Sub/Origin mismatch) | 403 Forbidden | 403 Forbidden | PASSED |
| TB-008 | Bucket | Manual File Modification | Integrity Check Fails | Integrity Check Fails | PASSED |
| TB-009 | Bridge/Core | Altered Header Alg | 401 Unauthorized | 401 Unauthorized | PASSED |

## Verification Command
`python day1_hardening_test.py`
