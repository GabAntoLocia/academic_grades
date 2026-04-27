"""
Shared infrastructure — password hashing utility.
Uses PBKDF2-HMAC-SHA256 (Python stdlib) — zero extra deps.
Interface matches passlib.CryptContext: .hash() / .verify()
"""
import hashlib, hmac, os, base64


class PasswordHasher:
    ITERATIONS = 260_000
    ALGO = "sha256"
    PREFIX = "$pbkdf2-sha256$"

    def hash(self, password: str) -> str:
        salt = os.urandom(16)
        dk = hashlib.pbkdf2_hmac(self.ALGO, password.encode(), salt, self.ITERATIONS)
        salt_b64 = base64.b64encode(salt).decode()
        dk_b64   = base64.b64encode(dk).decode()
        return f"{self.PREFIX}{self.ITERATIONS}${salt_b64}${dk_b64}"

    def verify(self, password: str, hashed: str) -> bool:
        try:
            parts = hashed.split("$")
            iterations  = int(parts[2])
            salt        = base64.b64decode(parts[3])
            expected_dk = base64.b64decode(parts[4])
            dk = hashlib.pbkdf2_hmac(self.ALGO, password.encode(), salt, iterations)
            return hmac.compare_digest(dk, expected_dk)
        except Exception:
            return False


pwd_hasher = PasswordHasher()
