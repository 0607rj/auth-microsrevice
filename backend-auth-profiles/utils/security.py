import jwt
from utils.db import client
import datetime
from Crypto.Random import get_random_bytes
import base64
from starlette.responses import JSONResponse
import hashlib
import functools
import os
from pymongo import ReturnDocument


JWT_ACCESS_TOKEN_EXPIRY = datetime.timedelta(days=1)
JWT_REFRESH_TOKEN_EXPIRY = datetime.timedelta(days=3)

async def hash_password(password: str):
    return base64.b64encode(
        hashlib.pbkdf2_hmac(
            "sha256",  # The hash digest algorithm for HMAC
            password.encode("iso-8859-1"),  # Convert the password to bytes
            os.getenv("SECRET_KEY").encode("iso-8859-1"),  # Provide the salt
            100000,  # It is recommended to use at least 100,000 iterations of SHA-256
        )
    ).decode("iso-8859-1")


async def authenticate(email: str, password: str, required_fields: dict = {"_id": True}) -> bool:
    user = None

    user = client.auth.profile.find_one(
        {"email": email, "password": await hash_password(password)}, required_fields
    )

    return (True, user) if user else (False, None)


async def generate_payloads(user_id):
    present_time = datetime.datetime.now()
    print("Got current time")
    jti = base64.b64encode(get_random_bytes(32)).decode("iso-8859-1")
    print("huh")
    return {
        "access": {"typ": "access", "exp": (present_time + JWT_ACCESS_TOKEN_EXPIRY).timestamp(), "id": user_id, "jti": jti},
        "refresh": {
            "typ": "refresh",
            "exp": (present_time + JWT_REFRESH_TOKEN_EXPIRY).timestamp(),
            "iat": present_time.timestamp(),
            "id": user_id,
            "jti": jti,
        },
    }


async def generate_tokens(user_id):
    print("Generating")
    payloads = await generate_payloads(user_id)
    print("PAYLOAD", payloads)
    tokens = {
        "refresh_token": await generate_refresh_token(payloads.get("refresh")),
        "access_token": await generate_access_token(payloads.get("access")),
    }
    return tokens


async def generate_refresh_token(payload: dict):
    print("Generating refresh token")

    # Find and delete the old token
    jwt_obj = client.auth.jwt.find_one_and_delete(
        {"user_id": payload.get("id")},
        return_document=ReturnDocument.BEFORE  # Optional: returns the document before deletion
    )

    # Create an index on "iat" with expiration
    client.auth.jwt.create_index(
        [("iat", 1)],  # 1 indicates ascending order
        expireAfterSeconds=int(JWT_REFRESH_TOKEN_EXPIRY.total_seconds())
    )

    # Insert the new token data
    data = {"user_id": payload.get("id"), "jti": payload.get("jti"), "iat": payload.get("iat")}
    client.auth.jwt.insert_one(data)

    # Return encoded JWT
    return jwt.encode(payload=payload, algorithm="HS256", key="i#%%(nqkzw#3xrkwj8f_#+yl4wz91_=#=u-8j1v-pbho_(r(u7")


async def generate_access_token(payload: dict):
    return jwt.encode(payload=payload, algorithm="HS256", key="i#%%(nqkzw#3xrkwj8f_#+yl4wz91_=#=u-8j1v-pbho_(r(u7")


async def refresh_to_access(token):
    pts = datetime.datetime.now()
    try:
        payload = jwt.decode(token, algorithms=["HS256"], key="i#%%(nqkzw#3xrkwj8f_#+yl4wz91_=#=u-8j1v-pbho_(r(u7")
        assert payload.get("typ") == "refresh", "Not Refresh Token"
        assert pts.timestamp() < payload.get("exp"), "Refresh Token Expired"
    except jwt.exceptions.DecodeError as e:
        raise e
    except AssertionError as e:
        raise e
    access_payload = {
        "typ": "access",
        "exp": (pts + JWT_ACCESS_TOKEN_EXPIRY).timestamp(),
        "id": payload.get("id"),
        "jti": payload.get("jti"),
    }
    return jwt.encode(payload=access_payload, algorithm="HS256", key="i#%%(nqkzw#3xrkwj8f_#+yl4wz91_=#=u-8j1v-pbho_(r(u7")


async def verify_access_token(token):
    present_time = datetime.datetime.now()
    try:
        payload = jwt.decode(token, algorithms=["HS256"], key="i#%%(nqkzw#3xrkwj8f_#+yl4wz91_=#=u-8j1v-pbho_(r(u7",options={"verify_exp": False})
        if payload.get("typ") != "access":
            raise jwt.exceptions.InvalidKeyError("Refresh token sent")

        if present_time.timestamp() > payload.get("exp"):
            raise jwt.exceptions.ExpiredSignatureError("Token Invalid or Expired")

        return True, payload.get("id")

    except Exception as e:
        raise e


def jwt_authentication(endpoint, *args, **kwargs):
    @functools.wraps(endpoint)
    async def inner(self, request, **kwargs):
        try:
            # print(request.headers)
            token = request.headers["authorization"].split(" ")[1]

            res, user_id = await verify_access_token(token)

        except jwt.exceptions.ExpiredSignatureError as e:
            print(e)
            return JSONResponse(content={"message": str(e), "status": False}, status_code=401)

        except jwt.exceptions.InvalidKeyError as e:
            return JSONResponse(content={"message": str(e), "status": False}, status_code=401)

        except Exception as e:
            return JSONResponse(content={"message": str(e), "status": False}, status_code=401)

        if res:
            request.user_id = user_id
            return await endpoint(self, request, **kwargs)

    return inner


def loose_jwt_auth(endpoint, *args, **kwargs):
    @functools.wraps(endpoint)
    async def inner(self, request, **kwargs):
        try:
            # print(request.headers)

            authorization = request.headers.get("authorization")

            if not authorization:
                request.is_authenticated = lambda: False
                return await endpoint(self, request, **kwargs)

            token = authorization.split(" ")[1]

            res, user_id = await verify_access_token(token)

        except jwt.exceptions.ExpiredSignatureError as e:
            return JSONResponse(content={"message": str(e), "status": False}, status_code=418)

        except jwt.exceptions.InvalidKeyError as e:
            return JSONResponse(content={"message": str(e), "status": False}, status_code=401)

        except Exception as e:
            return JSONResponse(content={"message": str(e), "status": False}, status_code=401)

        if res:
            request.is_authenticated = lambda: True
            request.user_id = user_id
            return await endpoint(self, request, **kwargs)

    return inner
