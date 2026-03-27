"""
Serializers for User authentication and registration.
Handles validation and transformation of user data.
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from users.models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    Returns user data without password.
    """
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    
    Validation Rules:
    - Email must be unique
    - Password must be at least 8 characters
    - Password confirmation must match
    - First name and last name required
    """
    
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password', 'password_confirm']
    
    def validate(self, data):
        """
        Validate that passwords match.
        """
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({
                'password': 'Passwords do not match.'
            })
        return data
    
    def validate_email(self, value):
        """
        Validate that email is unique.
        """
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('This email is already registered.')
        return value
    
    def create(self, validated_data):
        """
        Create a new user with validated data.
        """
        validated_data.pop('password_confirm')  # Remove confirmation field
        user = User.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    Validates credentials and returns user object if valid.
    """
    
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        """
        Authenticate user with email and password.
        """
        email = data.get('email')
        password = data.get('password')
        
        if email and password:
            # Authenticate using Django's authenticate function
            # Note: authenticate expects username, but our USERNAME_FIELD is email
            user = User.objects.filter(email=email).first()
            
            if user and user.check_password(password):
                if not user.is_active:
                    raise serializers.ValidationError('This user account is inactive.')
                data['user'] = user
            else:
                raise serializers.ValidationError('Invalid email or password.')
        else:
            raise serializers.ValidationError('Must include email and password.')
        
        return data


class TokenVerifySerializer(serializers.Serializer):
    """
    Serializer for token verification.
    Returns user data if token is valid.
    (Token validation is handled by JWT authentication class)
    """
    
    token = serializers.CharField()
    
    class Meta:
        fields = ['token']
