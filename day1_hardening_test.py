import requests
import jwt
import time
import json
import os
import hashlib
import datetime
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

CORE_URL = "http://localhost:5503"
BRIDGE_URL = "http://localhost:5500"
FLOW_URL = "http://localhost:5502"

ISSUER = "insight-core.sovereign.stack"
AUDIENCE = "sovereign-services"

def generate_bad_key():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ).decode()

def run_test(name, func):
    print(f"--- Running Test: {name} ---")
    try:
        func()
        print(f"Result: SUCCESS\n")
        return True
    except Exception as e:
        print(f"Result: FAILED - {str(e)}\n")
        return False

def test_happy_path():
    # 1. Get token from Core
    resp = requests.post(f"{CORE_URL}/auth/token?service_name=test-service")
    token = resp.json()["access_token"]
    print("[+] Obtained valid token from Core")

    # 2. Call Bridge
    resp = requests.get(f"{BRIDGE_URL}/enforce", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200, f"Bridge rejected valid token: {resp.text}"
    print("[+] Bridge successfully validated RS256 token")

    # 3. Call Flow
    telemetry = {"decision_id": "test-123", "action": "grant", "resource": "vault", "origin": "test-service"}
    resp = requests.post(f"{FLOW_URL}/ingest", json=telemetry, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200, f"Flow rejected valid token: {resp.text}"
    print("[+] Flow successfully ingested telemetry")

def test_algorithm_downgrade():
    # Attempt HS256 with a simple secret (attacker doesn't need the public key if the server is vulnerable to alg downgrade)
    # The vulnerability would be if the server accepted HS256 and we could sign it with something it uses as a secret.
    # Here we just prove the server REJECTS HS256 regardless.
    bad_token = jwt.encode({"iss": ISSUER, "aud": AUDIENCE, "sub": "attacker", "exp": time.time()+3600}, "some-secret", algorithm="HS256")
    
    resp = requests.get(f"{BRIDGE_URL}/enforce", headers={"Authorization": f"Bearer {bad_token}"})
    # Bridge should reject because HS256 is not in allowed_algorithms
    assert resp.status_code != 200, "Critical Failure: Bridge ALLOWED HS256 algorithm!"
    print("[+] Bridge successfully blocked HS256 algorithm")


def test_expired_token():
    # Manual token creation to ensure it's expired
    private_key = None
    with open("c:/Users/Admin/Desktop/Sovereign Stack/insight-core/keys/private_key.pem", "r") as f:
        private_key = f.read()
    
    payload = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "sub": "expired-service",
        "iat": datetime.datetime.utcnow() - datetime.timedelta(hours=2),
        "exp": datetime.datetime.utcnow() - datetime.timedelta(hours=1)
    }
    token = jwt.encode(payload, private_key, algorithm="RS256")
    
    resp = requests.get(f"{BRIDGE_URL}/enforce", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401 and "expired" in resp.text.lower(), f"Failed to reject expired token: {resp.text}"
    print("[+] Bridge successfully rejected expired token")

def test_missing_audience():
    private_key = None
    with open("c:/Users/Admin/Desktop/Sovereign Stack/insight-core/keys/private_key.pem", "r") as f:
        private_key = f.read()
    
    payload = {
        "iss": ISSUER,
        "sub": "no-aud-service",
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    token = jwt.encode(payload, private_key, algorithm="RS256")
    
    resp = requests.get(f"{BRIDGE_URL}/enforce", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401, f"Bridge allowed token with missing audience: {resp.text}"
    print("[+] Bridge successfully rejected token without audience")

def test_identity_spoofing():
    resp = requests.post(f"{CORE_URL}/auth/token?service_name=bridge-service")
    token = resp.json()["access_token"]
    
    # Attempt to spoof origin as 'malicious-service'
    telemetry = {"decision_id": "spoof-001", "origin": "malicious-service"}
    resp = requests.post(f"{FLOW_URL}/ingest", json=telemetry, headers={"Authorization": f"Bearer {token}"})
    
    assert resp.status_code == 403, f"Flow allowed identity spoofing! {resp.text}"
    print("[+] Flow successfully blocked identity spoofing (Origin/Sub mismatch)")

def test_tamper_detection():
    # Clear ledger first (optional, but good for clean test)
    ledger_path = "c:/Users/Admin/Desktop/Sovereign Stack/bucket/data/tamper_evident_ledger.jsonl"
    if os.path.exists(ledger_path): os.remove(ledger_path)

    # 1. Ingest clean data
    resp = requests.post(f"{CORE_URL}/auth/token?service_name=tamper-test")
    token = resp.json()["access_token"]
    requests.post(f"{FLOW_URL}/ingest", json={"data": "secure", "origin": "tamper-test"}, headers={"Authorization": f"Bearer {token}"})
    
    # 2. Verify clean
    resp = requests.get(f"{FLOW_URL}/verify")
    assert resp.json()["valid"] is True, "Integrity check failed on clean data"
    print("[+] Chain integrity verified for clean data")

    # 3. Tamper
    with open(ledger_path, "r") as f:
        lines = f.readlines()
    entry = json.loads(lines[-1])
    entry["payload"]["data"] = "MALICIOUS"
    lines[-1] = json.dumps(entry) + "\n"
    with open(ledger_path, "w") as f:
        f.writelines(lines)
    
    # 4. Detect
    resp = requests.get(f"{FLOW_URL}/verify")
    assert resp.json()["valid"] is False, "Failed to detect tamper!"
    print("[+] Tamper detection system successfully alerted on payload modification")

if __name__ == "__main__":
    results = []
    results.append(run_test("Happy Path (Trust Boundary Verification)", test_happy_path))
    results.append(run_test("Algorithm Downgrade (HS256 Attack)", test_algorithm_downgrade))
    results.append(run_test("Expired Token Handling", test_expired_token))
    results.append(run_test("Missing Audience Enforcement", test_missing_audience))
    results.append(run_test("Identity Spoofing Prevention", test_identity_spoofing))
    results.append(run_test("Tamper-Evident Ledger Integrity", test_tamper_detection))
    
    if all(results):
        print("\nALL SECURITY BOUNDARIES VERIFIED.")
    else:
        print("\nSOME SECURITY BOUNDARIES ARE WEAK.")
        exit(1)

