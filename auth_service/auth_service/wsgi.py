"""
WSGI config for auth_service project.
Enables the Django development server and production deployments.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_service.settings')
application = get_wsgi_application()
