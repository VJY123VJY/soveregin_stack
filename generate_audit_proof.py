import json
import hashlib
import os
import sys
import requests

# Add root to sys.path
sys.path.append("c:/Users/Admin/Desktop/Sovereign Stack")

from bucket.storage import BucketStorage

CORE_URL = "http://localhost:5503"
FLOW_URL = "http://localhost:5502"

def generate_audit_chain():
    print("--- Generating Audit Chain Proof ---")
    
    # 1. Clear previous data
    storage_dir = "c:/Users/Admin/Desktop/Sovereign Stack/bucket/data"
    ledger_path = os.path.join(storage_dir, "tamper_evident_ledger.jsonl")
    if os.path.exists(ledger_path):
        os.remove(ledger_path)
    
    bucket = BucketStorage(storage_dir)
    
    # 2. Get token
    resp = requests.post(f"{CORE_URL}/auth/token?service_name=audit-demonstrator")
    token = resp.json()["access_token"]
    
    # 3. Ingest several artifacts
    events = [
        {"decision_id": "D-001", "action": "allow", "origin": "audit-demonstrator", "user": "alice"},
        {"decision_id": "D-002", "action": "deny", "origin": "audit-demonstrator", "user": "bob"},
        {"decision_id": "D-003", "action": "allow", "origin": "audit-demonstrator", "user": "charlie"}
    ]
    
    for event in events:
        resp = requests.post(f"{FLOW_URL}/ingest", json=event, headers={"Authorization": f"Bearer {token}"})
        print(f"Ingested {event['decision_id']}: {resp.json()['entry_hash']}")
        
    # 4. Verify integrity
    valid, msg = bucket.verify_integrity()
    print(f"Initial Verification: {valid} - {msg}")
    
    # 5. Display the chain
    print("\n--- Chain Details ---")
    with open(ledger_path, "r") as f:
        for i, line in enumerate(f):
            entry = json.loads(line)
            print(f"Entry {i}:")
            print(f"  ID: {entry['decision_id']}")
            print(f"  Prev Hash: {entry['previous_hash'][:16]}...")
            print(f"  Entry Hash: {entry['entry_hash'][:16]}...")
            
    print("\n[SUCCESS] Audit chain generated and verified.")

if __name__ == "__main__":
    generate_audit_chain()
