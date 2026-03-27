"""
URL routing for users/auth endpoints.
"""

from django.urls import path
from users.views import (
    RegisterAPIView,
    LoginAPIView,
    RefreshTokenAPIView,
    VerifyTokenAPIView,
    UserProfileAPIView,
)

urlpatterns = [
    # Authentication endpoints
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('token/refresh/', RefreshTokenAPIView.as_view(), name='token_refresh'),
    path('token/verify/', VerifyTokenAPIView.as_view(), name='token_verify'),
    
    # User profile endpoints
    path('me/', UserProfileAPIView.as_view(), name='user_profile'),
]
