import datetime as dt, hashlib, hmac, os, secrets
from pathlib import Path
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .database import get_db
from ..models import User

key_file = Path(".secret")
if not os.getenv("SECRET_KEY") and not key_file.exists():
    key_file.write_text(secrets.token_hex(32))
SECRET = os.getenv("SECRET_KEY") or key_file.read_text()


def hash_password(pw: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 200_000).hex()
    return f"{salt}${digest}"


def check_password(pw: str, stored: str) -> bool:
    return hmac.compare_digest(hash_password(pw, stored.split("$")[0]), stored)


def make_token(user: User) -> str:
    exp = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=7)
    return jwt.encode({"sub": str(user.id), "pw": user.password_hash[:12], "exp": exp}, SECRET, "HS256")


def current_user(cred: HTTPAuthorizationCredentials = Depends(HTTPBearer()), db=Depends(get_db)) -> User:
    try:
        data = jwt.decode(cred.credentials, SECRET, ["HS256"])
        user = db.get(User, int(data["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        user = None
    if not user or data.get("pw") != user.password_hash[:12]:
        raise HTTPException(401, "Please sign in again")
    return user
