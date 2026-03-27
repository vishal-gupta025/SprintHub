"""
Main URL routing for auth_service.
Routes all authentication and token endpoints.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),  # Auth endpoints: /api/auth/register, /api/auth/login, etc.
]
