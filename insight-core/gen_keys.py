import os
import secrets
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def generate_keys(directory):
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, "private_key.pem"), "wb") as f:
        f.write(private_pem)
    with open(os.path.join(directory, "public_key.pem"), "wb") as f:
        f.write(public_pem)
    print(f"Keys generated in {directory}")

if __name__ == "__main__":
    generate_keys("c:/Users/Admin/Desktop/Sovereign Stack/insight-core/keys")
