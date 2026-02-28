from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import os
from datetime import datetime, timezone, timedelta
from customer_auth import decode_customer_token

JWT_SECRET = os.environ.get("JWT_SECRET")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
PARTNER_JWT_SECRET = JWT_SECRET + "_partner"

security = HTTPBearer()


def create_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=["HS256"])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def verify_customer_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        return decode_customer_token(credentials.credentials)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def create_partner_token(partner_id: str, username: str):
    return jwt.encode(
        {"partner_id": partner_id, "username": username, "exp": datetime.now(timezone.utc) + timedelta(days=7)},
        PARTNER_JWT_SECRET, algorithm="HS256"
    )


async def verify_partner_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, PARTNER_JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Partner token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid partner token")
