"""
users/serializers.py

Serializers validate and clean incoming request data before it
reaches the view logic. Think of them as form validators.
"""

from rest_framework import serializers


class SignupSerializer(serializers.Serializer):
    """
    Validates the data when a new user signs up.
    All fields are required. Password must be at least 6 characters.
    """
    name = serializers.CharField(min_length=2, max_length=100)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=6, write_only=True)


class LoginSerializer(serializers.Serializer):
    """
    Validates the data when a user tries to log in.
    Only email and password are needed.
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
