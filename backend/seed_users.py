"""
seed_users.py

Run this script ONCE to create demo users for all roles in MongoDB.
Usage: python seed_users.py (from inside backend/ directory with venv active)

This bypasses the signup API so we can set roles directly.
"""

import sys
import os

# Add the backend directory to the Python path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

import django
django.setup()

from users.db_helpers import hash_password, users_collection
from datetime import datetime

# ── Demo Users to Seed ────────────────────────────────────────────────────────
DEMO_USERS = [
    {
        "name":       "Super Admin",
        "email":      "admin@assetflow.com",
        "password":   "admin123",
        "role":       "Admin",
        "status":     "Active",
    },
    {
        "name":       "Asset Manager",
        "email":      "manager@assetflow.com",
        "password":   "manager123",
        "role":       "Asset Manager",
        "status":     "Active",
    },
    {
        "name":       "Department Head",
        "email":      "head@assetflow.com",
        "password":   "head123",
        "role":       "Department Head",
        "status":     "Active",
    },
    {
        "name":       "John Employee",
        "email":      "employee@assetflow.com",
        "password":   "employee123",
        "role":       "Employee",
        "status":     "Active",
    },
]

def seed():
    print("\nSeeding demo users into MongoDB...\n")

    for user in DEMO_USERS:
        email = user["email"]

        # Remove old entry if exists (so we can re-run safely)
        users_collection.delete_one({"email": email})

        doc = {
            "name":          user["name"],
            "email":         email,
            "password":      hash_password(user["password"]),
            "role":          user["role"],
            "department_id": None,
            "status":        user["status"],
            "created_at":    datetime.utcnow(),
        }
        users_collection.insert_one(doc)

        print(f"  [OK]  {user['role']:<20}  Email: {email:<35}  Password: {user['password']}")

    print("\nAll demo users created successfully!\n")

if __name__ == "__main__":
    seed()
