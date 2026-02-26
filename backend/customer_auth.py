import bcrypt
import jwt
import os
import uuid
from datetime import datetime, timezone, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase


def _get_secret():
    return os.environ.get("JWT_SECRET")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_customer_token(email: str) -> str:
    return jwt.encode({
        "sub": email,
        "type": "customer",
        "exp": datetime.now(timezone.utc) + timedelta(days=30),
        "iat": datetime.now(timezone.utc),
    }, _get_secret(), algorithm="HS256")


def decode_customer_token(token: str) -> str:
    payload = jwt.decode(token, _get_secret(), algorithms=["HS256"])
    if payload.get("type") != "customer":
        raise jwt.InvalidTokenError("Not a customer token")
    return payload["sub"]


async def register_customer(db: AsyncIOMotorDatabase, email: str, password: str, firstName: str, lastName: str):
    email = email.lower().strip()
    existing = await db.customers.find_one({"email": email})
    if existing:
        return None, "An account with this email already exists"

    doc = {
        "id": str(uuid.uuid4()),
        "email": email,
        "passwordHash": hash_password(password),
        "firstName": firstName,
        "lastName": lastName,
        "phone": "",
        "addresses": [],
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.customers.insert_one(doc)
    token = create_customer_token(email)
    return {"token": token, "email": email, "firstName": firstName, "lastName": lastName}, None


async def login_customer(db: AsyncIOMotorDatabase, email: str, password: str):
    email = email.lower().strip()
    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer or not verify_password(password, customer["passwordHash"]):
        return None, "Invalid email or password"
    token = create_customer_token(email)
    return {
        "token": token,
        "email": customer["email"],
        "firstName": customer["firstName"],
        "lastName": customer["lastName"],
    }, None


async def get_customer_profile(db: AsyncIOMotorDatabase, email: str):
    customer = await db.customers.find_one({"email": email}, {"_id": 0, "passwordHash": 0})
    return customer


async def update_customer_profile(db: AsyncIOMotorDatabase, email: str, updates: dict):
    allowed = {"firstName", "lastName", "phone"}
    clean = {k: v for k, v in updates.items() if k in allowed and v is not None}
    if clean:
        await db.customers.update_one({"email": email}, {"$set": clean})
    return await get_customer_profile(db, email)


async def get_customer_orders(db: AsyncIOMotorDatabase, email: str):
    orders = await db.orders.find(
        {"customer.email": email},
        {"_id": 0}
    ).sort("createdAt", -1).to_list(100)
    return orders


async def add_customer_address(db: AsyncIOMotorDatabase, email: str, address: dict):
    address["id"] = str(uuid.uuid4())
    await db.customers.update_one({"email": email}, {"$push": {"addresses": address}})
    return address


async def delete_customer_address(db: AsyncIOMotorDatabase, email: str, address_id: str):
    await db.customers.update_one(
        {"email": email},
        {"$pull": {"addresses": {"id": address_id}}}
    )
