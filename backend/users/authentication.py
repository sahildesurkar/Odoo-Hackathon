"""
users/authentication.py

Custom JWT authentication class for Django REST Framework.
Since we're using MongoDB (not Django's default database), we need to
build our own authentication backend that reads the JWT token,
verifies it, and loads the user from MongoDB.
"""

import os
import jwt
from datetime import datetime, timedelta
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from dotenv import load_dotenv
from .db_helpers import get_user_by_id, format_user

load_dotenv()

# Secret key used to sign and verify tokens
JWT_SECRET = os.getenv("JWT_SECRET_KEY", "assetflow_jwt_secret_key")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24  # Token is valid for 24 hours


def generate_token(user_id, role):
    """
    Creates a signed JWT token containing the user's ID and role.
    The token expires after JWT_EXPIRY_HOURS hours.
    """
    payload = {
        "user_id": str(user_id),
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRY_HOURS),
        "iat": datetime.utcnow(),  # Issued at time
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token


def decode_token(token):
    """
    Decodes and verifies a JWT token.
    Returns the payload dictionary if valid, or raises an exception.
    """
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed("Token has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise AuthenticationFailed("Invalid token. Please log in again.")


class SimpleUser:
    """
    A simple user object that DRF can work with.
    Since we're not using Django's built-in User model, we create
    a lightweight class that holds the user data from MongoDB.
    """
    def __init__(self, user_data):
        self.id = user_data["id"]
        self.email = user_data["email"]
        self.name = user_data.get("name", "")
        self.role = user_data.get("role", "Employee")
        self.department_id = user_data.get("department_id")
        self.is_authenticated = True   # Required by DRF
        self.is_active = user_data.get("status") == "Active"


class MongoDBJWTAuthentication(BaseAuthentication):
    """
    Custom authentication class that:
    1. Reads the Authorization header from the request
    2. Extracts and decodes the JWT token
    3. Loads the user from MongoDB
    4. Returns the user so DRF can attach it to request.user
    """

    def authenticate(self, request):
        # Get the Authorization header value
        auth_header = request.headers.get("Authorization", "")

        # We expect format: "Bearer <token>"
        if not auth_header.startswith("Bearer "):
            return None  # No token found — DRF will apply permission checks

        token = auth_header.split(" ")[1]

        # Decode and verify the token
        payload = decode_token(token)

        # Load the user from MongoDB
        user_doc = get_user_by_id(payload["user_id"])
        if not user_doc:
            raise AuthenticationFailed("User not found.")

        user_data = format_user(user_doc)
        user = SimpleUser(user_data)

        return (user, token)  # DRF expects a (user, token) tuple
