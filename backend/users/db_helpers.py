"""
users/db_helpers.py

This file contains all MongoDB database operations for the users collection.
Each function is small and does exactly one job (clean architecture principle).
"""

import hashlib
import os
from bson import ObjectId
from core.db import db

# MongoDB collection for users
users_collection = db["users"]


def hash_password(plain_password):
    """
    Converts a plain text password into a SHA-256 hash for secure storage.
    We use a salt (random bytes) combined with the password to make it unique.
    """
    salt = os.urandom(16).hex()  # Generate a random salt
    hashed = hashlib.sha256((salt + plain_password).encode()).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(plain_password, stored_password):
    """
    Checks if a plain text password matches the stored hashed password.
    Splits the stored value into salt and hash, then re-hashes the input.
    """
    try:
        salt, hashed = stored_password.split(":")
        return hashlib.sha256((salt + plain_password).encode()).hexdigest() == hashed
    except Exception:
        return False


def create_user(name, email, password):
    """
    Creates a new user document in MongoDB.
    All new users get 'Employee' role by default (per the problem statement).
    Returns the inserted document's ID as a string.
    """
    # Check if email already exists before creating
    if users_collection.find_one({"email": email}):
        return None  # Email already registered

    user_doc = {
        "name": name,
        "email": email,
        "password": hash_password(password),
        "role": "Employee",           # Default role — only Admin can promote
        "department_id": None,        # Will be set by Admin later
        "status": "Active",
        "created_at": __import__("datetime").datetime.utcnow(),
    }

    result = users_collection.insert_one(user_doc)
    return str(result.inserted_id)


def get_user_by_email(email):
    """
    Finds a user by their email address.
    Returns the full user document or None if not found.
    """
    user = users_collection.find_one({"email": email})
    return user


def get_user_by_id(user_id):
    """
    Finds a user by their MongoDB ObjectId string.
    Returns the full user document or None if not found.
    """
    try:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        return user
    except Exception:
        return None


def format_user(user):
    """
    Converts a MongoDB user document into a clean Python dictionary.
    Removes the password field and converts _id to a string.
    """
    if not user:
        return None
    return {
        "id": str(user["_id"]),
        "name": user.get("name", ""),
        "email": user.get("email", ""),
        "role": user.get("role", "Employee"),
        "department_id": str(user["department_id"]) if user.get("department_id") else None,
        "status": user.get("status", "Active"),
    }
