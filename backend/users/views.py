"""
users/views.py

API Views for user authentication:
- SignupView    : POST /api/auth/signup/   → creates a new Employee account
- LoginView     : POST /api/auth/login/    → validates credentials and returns JWT token
- MeView        : GET  /api/auth/me/       → returns the currently authenticated user's profile
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from .serializers import SignupSerializer, LoginSerializer
from .db_helpers import create_user, get_user_by_email, verify_password, format_user
from .authentication import generate_token


class SignupView(APIView):
    """
    Handles new user registration.
    Anyone can access this endpoint (no token required).
    Signup always creates an 'Employee' role account.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        # Validate the incoming request data
        serializer = SignupSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        name = serializer.validated_data["name"]
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        # Try to create the user in MongoDB
        user_id = create_user(name, email, password)

        if user_id is None:
            # Email is already registered
            return Response(
                {"error": "An account with this email already exists."},
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {"message": "Account created successfully. Please log in."},
            status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    """
    Handles user login.
    Validates the email and password, then returns a JWT token.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        # Validate the incoming request data
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        # Look up the user by email
        user_doc = get_user_by_email(email)
        if not user_doc:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Verify the password
        if not verify_password(password, user_doc["password"]):
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Check if user account is active
        if user_doc.get("status") != "Active":
            return Response(
                {"error": "Your account has been deactivated. Please contact Admin."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Generate a JWT token
        user_data = format_user(user_doc)
        token = generate_token(user_data["id"], user_data["role"])

        return Response({
            "message": "Login successful.",
            "token": token,
            "user": user_data,
        }, status=status.HTTP_200_OK)


class MeView(APIView):
    """
    Returns the profile of the currently authenticated user.
    Requires a valid JWT token in the Authorization header.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # request.user is set by our MongoDBJWTAuthentication class
        user = request.user
        return Response({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "department_id": user.department_id,
        }, status=status.HTTP_200_OK)
