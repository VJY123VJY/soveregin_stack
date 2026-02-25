from fastapi import FastAPI, Header, HTTPException, Depends
import jwt
import requests
import os
import time
from bucket.storage import BucketStorage

app = FastAPI(title="InsightFlow - Telemetry")

# Configuration
CORE_URL = "http://localhost:5503"
EXPECTED_ISSUER = "insight-core.sovereign.stack"
EXPECTED_AUDIENCE = "sovereign-services"
ALLOWED_ALGORITHM = "RS256"

# Initialize Storage
bucket = BucketStorage("c:/Users/Admin/Desktop/Sovereign Stack/bucket/data")

# Cache for Core's public key
key_cache = {
    "key": None,
    "kid": None,
    "last_fetch": 0
}

def get_core_public_key():
    global key_cache
    if key_cache["key"] and (time.time() - key_cache["last_fetch"] < 3600):
        return key_cache["key"], key_cache["kid"]
    
    try:
        response = requests.get(f"{CORE_URL}/auth/public-key")
        response.raise_for_status()
        data = response.json()
        key_cache["key"] = data["public_key"]
        key_cache["kid"] = data.get("kid")
        key_cache["last_fetch"] = time.time()
        return key_cache["key"], key_cache["kid"]
    except Exception as e:
        print(f"Error fetching Core public key: {e}")
        return None, None

async def verify_token(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.split(" ")[1]
    
    # Pre-parse header
    try:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != ALLOWED_ALGORITHM:
            raise HTTPException(status_code=401, detail="Forbidden: Illegal algorithm")
    except Exception as e:
        if isinstance(e, HTTPException): raise e
        raise HTTPException(status_code=401, detail=f"Invalid header: {str(e)}")

    public_key, _ = get_core_public_key()
    
    if not public_key:
        raise HTTPException(status_code=503, detail="Authority public key unavailable")

    try:
        payload = jwt.decode(
            token, 
            public_key, 
            algorithms=[ALLOWED_ALGORITHM],
            issuer=EXPECTED_ISSUER,
            audience=EXPECTED_AUDIENCE,
            options={"require": ["exp", "iss", "aud", "sub"]}
        )
        return payload
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Cryptographic boundary breach: {str(e)}")

@app.post("/ingest")
async def ingest_telemetry(event: dict, payload: dict = Depends(verify_token)):
    """Ingest telemetry and persist with tamper-evident hash."""
    # Anti-spoofing: Ensure the event claims match the token subject if provided
    service_identity = payload.get("sub")
    if "origin" in event and event["origin"] != service_identity:
        raise HTTPException(status_code=403, detail="Identity spoofing detected: origin mismatch")

    decision_id = event.get("decision_id", "anon-" + os.urandom(4).hex())
    
    # Store in bucket
    entry_hash = bucket.persist_artifact(decision_id, event)
    
    return {
        "status": "ingested",
        "entry_hash": entry_hash,
        "verified_by": service_identity,
        "integrity": "tamper_evident_persist"
    }

@app.get("/verify")
async def verify_chain():
    """Verify the integrity of the stored telemetry."""
    valid, message = bucket.verify_integrity()
    return {"valid": valid, "details": message}

if __name__ == "__main__":
    import uvicorn
    import sys
    # Add parent dir to sys.path to find bucket module
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    uvicorn.run(app, host="0.0.0.0", port=5502)

