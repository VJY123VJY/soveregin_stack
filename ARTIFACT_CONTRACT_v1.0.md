# Artifact Persistence Contract v1.0

## Status: FROZEN
**Date:** 2026-02-25
**Version:** 1.0

## 1. Description
This contract defines the immutable format for storing decision artifacts within the Sovereign Bucket.

## 2. Persistence Model
- **Format**: JSON Lines (`.jsonl`)
- **Hash Algorithm**: SHA-256
- **Storage Path**: `bucket/data/tamper_evident_ledger.jsonl`

## 3. Data Schema
Each entry in the ledger must contain:
| Field | Type | Description |
|---|---|---|
| `timestamp` | String | ISO 8601 UTC timestamp |
| `decision_id` | String | Unique ID for the decision |
| `payload` | Object | The actual telemetry/decision data |
| `payload_hash` | String | SHA-256 hash of the `payload` |
| `previous_hash` | String | The `entry_hash` of the preceding record |
| `entry_hash` | String | SHA-256 hash of all above fields |

## 4. Integrity Constraints
- Any change to `payload` MUST result in a `payload_hash` mismatch.
- Any deletion or reordering MUST result in a `previous_hash` chain break.
- Verification is performed by re-calculating the chain from the genesis block (`0...0`).
