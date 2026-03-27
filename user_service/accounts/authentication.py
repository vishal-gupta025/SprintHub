"""
Authentication layer for User Service.
Validates incoming Bearer JWT by calling Auth Service /token/verify endpoint.
"""

from dataclasses import dataclass
import requests
from django.conf import settings
from rest_framework import exceptions
from rest_framework.authentication import BaseAuthentication, get_authorization_header


@dataclass
class ServicePrincipal:
    """Represents authenticated subject propagated from Auth Service."""

    id: int
    email: str
    first_name: str = ''
    last_name: str = ''
    is_authenticated: bool = True


class AuthServiceJWTAuthentication(BaseAuthentication):
    """Authenticate by delegating token verification to Auth Service."""

    def authenticate_header(self, request):
        return 'Bearer'

    def authenticate(self, request):
        auth = get_authorization_header(request).split()
        if not auth:
            return None

        if len(auth) != 2 or auth[0].lower() != b'bearer':
            raise exceptions.AuthenticationFailed('Invalid Authorization header format. Use: Authorization: Bearer <access_token>.')

        try:
            token = auth[1].decode('utf-8')
        except UnicodeError as exc:
            raise exceptions.AuthenticationFailed('Invalid token encoding.') from exc

        verify_url = f"{settings.AUTH_SERVICE_URL.rstrip('/')}{settings.AUTH_VERIFY_ENDPOINT}"

        try:
            response = requests.post(
                verify_url,
                json={'token': token},
                timeout=settings.SERVICE_AUTH_TIMEOUT_SECONDS,
            )
        except requests.RequestException as exc:
            raise exceptions.AuthenticationFailed('Auth Service unavailable for token verification.') from exc

        if response.status_code != 200:
            raise exceptions.AuthenticationFailed('Invalid or expired token.')

        payload = response.json()
        user_data = payload.get('user') or {}
        if not payload.get('valid') or not user_data.get('id'):
            raise exceptions.AuthenticationFailed('Token verification failed.')

        principal = ServicePrincipal(
            id=user_data['id'],
            email=user_data.get('email', ''),
            first_name=user_data.get('first_name', ''),
            last_name=user_data.get('last_name', ''),
        )
        return principal, token
