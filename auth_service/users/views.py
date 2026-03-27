"""
API Views for authentication endpoints.
Implements Register, Login, Token Refresh, and Token Verification.

Architecture:
- Stateless JWT authentication
- No session storage
- Token validation on every request (via JWT middleware)
"""

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

from users.models import User
from users.serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    TokenVerifySerializer
)


class RegisterAPIView(APIView):
    """
    POST /api/auth/register/
    
    Register a new user with email and password.
    Returns user data and JWT tokens.
    
    Request:
    {
        "email": "user@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "password": "securepass123",
        "password_confirm": "securepass123"
    }
    
    Response:
    {
        "user": { user data },
        "access": "token",
        "refresh": "token"
    }
    """
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'user': UserSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):
    """
    POST /api/auth/login/
    
    Authenticate user with email and password.
    Returns JWT access and refresh tokens.
    
    Request:
    {
        "email": "user@example.com",
        "password": "securepass123"
    }
    
    Response:
    {
        "user": { user data },
        "access": "token",
        "refresh": "token"
    }
    """
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'user': UserSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)


class RefreshTokenAPIView(TokenRefreshView):
    """
    POST /api/auth/token/refresh/
    
    Refresh access token using refresh token.
    
    Request:
    {
        "refresh": "refresh_token"
    }
    
    Response:
    {
        "access": "new_access_token",
        "refresh": "new_refresh_token"
    }
    
    Note: Uses Django REST Framework SimpleJWT's built-in TokenRefreshView
    """
    permission_classes = [AllowAny]


class VerifyTokenAPIView(APIView):
    """
    POST /api/auth/token/verify/
    
    Verify access token validity.
    Returns user data if token is valid.
    
    Request:
    {
        "token": "access_token"
    }
    
    Response:
    {
        "valid": true,
        "user": { user data }
    }
    """
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        from rest_framework_simplejwt.tokens import AccessToken
        
        token = request.data.get('token')
        
        if not token:
            return Response({
                'valid': False,
                'error': 'Token is required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Decode and validate token
            AccessToken(token)
            
            # Extract user from token claims
            user_id = AccessToken(token).get('user_id')
            user = User.objects.get(id=user_id)
            
            return Response({
                'valid': True,
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response({
                'valid': False,
                'error': 'Invalid token.'
            }, status=status.HTTP_401_UNAUTHORIZED)


class UserProfileAPIView(APIView):
    """
    GET /api/auth/me/
    
    Returns current authenticated user's profile.
    Requires valid JWT token.
    
    Response:
    {
        "id": 1,
        "email": "user@example.com",
        "first_name": "John",
        "last_name": "Doe",
        ...
    }
    """
    
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request):
        """
        Update current user's profile.
        """
        user = request.user
        serializer = UserSerializer(user, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
