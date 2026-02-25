import hashlib
import json
import os
import datetime

class BucketStorage:
    def __init__(self, storage_dir):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        self.ledger_path = os.path.join(storage_dir, "tamper_evident_ledger.jsonl")

    def persist_artifact(self, decision_id, payload):
        """Store artifact with payload hash for tamper detection."""
        payload_str = json.dumps(payload, sort_keys=True)
        payload_hash = hashlib.sha256(payload_str.encode()).hexdigest()
        
        # Simple hash chaining
        prev_hash = self._get_last_hash()
        
        entry = {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "decision_id": decision_id,
            "payload": payload,
            "payload_hash": payload_hash,
            "previous_hash": prev_hash,
            "entry_hash": ""
        }
        
        # Calculate hash of the entry (excluding entry_hash itself)
        entry_str = json.dumps(entry, sort_keys=True)
        entry["entry_hash"] = hashlib.sha256(entry_str.encode()).hexdigest()
        
        with open(self.ledger_path, "a") as f:
            f.write(json.dumps(entry) + "\n")
            
        return entry["entry_hash"]

    def _get_last_hash(self):
        if not os.path.exists(self.ledger_path):
            return "0" * 64
        
        with open(self.ledger_path, "r") as f:
            lines = f.readlines()
            if not lines:
                return "0" * 64
            last_entry = json.loads(lines[-1])
            return last_entry["entry_hash"]

    def verify_integrity(self):
        """Verify the entire hash chain."""
        if not os.path.exists(self.ledger_path):
            return True, "Empty ledger"
            
        expected_prev_hash = "0" * 64
        line_no = 1
        
        with open(self.ledger_path, "r") as f:
            for line in f:
                entry = json.loads(line)
                stored_entry_hash = entry.pop("entry_hash")
                
                # Check previous hash chain
                if entry["previous_hash"] != expected_prev_hash:
                    return False, f"Chain broken at line {line_no}: expected prev {expected_prev_hash}, got {entry['previous_hash']}"
                
                # Verify payload hash
                payload_str = json.dumps(entry["payload"], sort_keys=True)
                calculated_payload_hash = hashlib.sha256(payload_str.encode()).hexdigest()
                if entry["payload_hash"] != calculated_payload_hash:
                    return False, f"Payload tamper detected at line {line_no}"
                
                # Verify entry hash
                entry["entry_hash"] = ""
                entry_str = json.dumps(entry, sort_keys=True)
                calculated_entry_hash = hashlib.sha256(entry_str.encode()).hexdigest()
                if calculated_entry_hash != stored_entry_hash:
                    return False, f"Entry hash mismatch at line {line_no}: calculated {calculated_entry_hash}, stored {stored_entry_hash}"

                
                expected_prev_hash = stored_entry_hash
                line_no += 1
                
        return True, "Integrity verified"
