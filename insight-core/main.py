from fastapi import FastAPI, HTTPException
import jwt
import datetime
import os
import base64
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

app = FastAPI(title="InsightCore - JWT Authority")

# Configuration
ISSUER = "insight-core.sovereign.stack"
AUDIENCE = "sovereign-services"
ALGORITHM = "RS256"
KEY_ID = "v1-core-key-001"

# Load keys
KEYS_DIR = os.path.join(os.path.dirname(__file__), "keys")
PRIVATE_KEY_PATH = os.path.join(KEYS_DIR, "private_key.pem")
PUBLIC_KEY_PATH = os.path.join(KEYS_DIR, "public_key.pem")

def get_private_key():
    with open(PRIVATE_KEY_PATH, "r") as f:
        return f.read()

def get_public_key_obj():
    with open(PUBLIC_KEY_PATH, "rb") as f:
        return serialization.load_pem_public_key(f.read())

def get_public_key_pem():
    with open(PUBLIC_KEY_PATH, "r") as f:
        return f.read()

@app.get("/auth/public-key")
async def public_key():
    """Expose the canonical public key for signature verification."""
    try:
        return {"public_key": get_public_key_pem(), "kid": KEY_ID}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/auth/jwks")
async def jwks():
    """Expose the public key in JWKS format (RFC 7517)."""
    try:
        pub_key = get_public_key_obj()
        numbers = pub_key.public_numbers()
        
        # Helper to base64url encode integers
        def b64url_encode(n):
            b = n.to_bytes((n.bit_length() + 7) // 8, byteorder='big')
            return base64.urlsafe_b64encode(b).decode('utf-8').rstrip('=')

        jwk = {
            "kty": "RSA",
            "kid": KEY_ID,
            "use": "sig",
            "alg": ALGORITHM,
            "n": b64url_encode(numbers.n),
            "e": b64url_encode(numbers.e)
        }
        return {"keys": [jwk]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/token")
async def create_token(service_name: str):
    """Issue a signed JWT for a service."""
    payload = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "sub": service_name,
        "iat": datetime.datetime.utcnow(),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1),
        "scope": "telemetry:write enclave:enforce"
    }
    
    headers = {"kid": KEY_ID}
    
    token = jwt.encode(payload, get_private_key(), algorithm=ALGORITHM, headers=headers)
    return {"access_token": token, "token_type": "bearer"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5503)

