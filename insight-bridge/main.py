from fastapi import FastAPI, Header, HTTPException, Depends
import jwt
import requests
import os
import time

app = FastAPI(title="InsightBridge - Enforcement")

# Configuration
CORE_URL = "http://localhost:5503"
EXPECTED_ISSUER = "insight-core.sovereign.stack"
EXPECTED_AUDIENCE = "sovereign-services"
ALLOWED_ALGORITHM = "RS256"

# Cache for Core's public key
key_cache = {
    "key": None,
    "kid": None,
    "last_fetch": 0
}

def get_core_public_key():
    global key_cache
    # Cache for 1 hour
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
    
    # Pre-parse header to check for kid if multiple keys were supported
    try:
        header = jwt.get_unverified_header(token)
        token_kid = header.get("kid")
        token_alg = header.get("alg")
        
        if token_alg != ALLOWED_ALGORITHM:
            raise HTTPException(status_code=401, detail=f"Invalid algorithm: {token_alg}. Only {ALLOWED_ALGORITHM} allowed.")
            
    except Exception as e:
        if isinstance(e, HTTPException): raise e
        raise HTTPException(status_code=401, detail=f"Invalid token header: {str(e)}")

    public_key, cached_kid = get_core_public_key()
    
    if not public_key:
        raise HTTPException(status_code=503, detail="Authority public key unavailable")

    try:
        # Strict RS256 validation, no algorithm downgrade allowed
        # issuer and audience are MANDATORY
        payload = jwt.decode(
            token, 
            public_key, 
            algorithms=[ALLOWED_ALGORITHM],
            issuer=EXPECTED_ISSUER,
            audience=EXPECTED_AUDIENCE,
            options={
                "require": ["exp", "iss", "aud", "sub"],
                "verify_iat": True,
                "verify_exp": True,
                "verify_iss": True,
                "verify_aud": True
            }
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidIssuerError:
        # User requirement: Enforce strict issuer validation
        raise HTTPException(status_code=401, detail="Forbidden: Trusted issuer mismatch")
    except jwt.InvalidAudienceError:
        raise HTTPException(status_code=401, detail="Forbidden: Audience mismatch")
    except jwt.InvalidAlgorithmError:
        raise HTTPException(status_code=401, detail="Forbidden: Algorithm not allowed")
    except jwt.InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Access denied: {str(e)}")

@app.get("/enforce")
async def enforce(payload: dict = Depends(verify_token)):
    """Decision endpoint protected by strict trust boundary."""
    return {
        "status": "allowed",
        "subject": payload.get("sub"),
        "protection": "cryptographically_enforced",
        "trust_boundary": "insight-core-sig-v1"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5500)

