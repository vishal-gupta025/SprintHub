# Auth Service - Microservices Project Management System

## Overview

The Auth Service is a standalone Django application that handles:
- User registration
- User login with JWT authentication
- Token refresh
- Token verification
- User profile management

## Architecture & Design Patterns

### Stateless JWT Authentication
- No session storage in the database
- Tokens are verified on every request
- Uses `djangorestframework-simplejwt` for JWT handling
- Supports token rotation for enhanced security

### Custom User Model
- Email-based authentication (instead of username)
- Password hashing with Django's built-in PBKDF2
- Extensible for future fields (phone, avatar, etc.)

### REST API Design
- All endpoints follow REST conventions
- Proper HTTP status codes
- Error messages with context
- Pagination support

## Endpoints

```
POST   /api/auth/register/          - Register new user
POST   /api/auth/login/             - Login and get tokens
POST   /api/auth/token/refresh/     - Refresh access token
POST   /api/auth/token/verify/      - Verify token validity
GET    /api/auth/me/                - Get current user profile
PUT    /api/auth/me/                - Update profile
```

## Setup Instructions

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Create .env file
```bash
copy .env.example .env  # On Windows
# OR
cp .env.example .env   # On Unix
```

### 4. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Admin)
```bash
python manage.py createsuperuser
# Email: admin@example.com
# First Name: Admin
# Last Name: User
# Password: (enter password)
```

### 6. Run Development Server
```bash
python manage.py runserver 8001
```

Server will be available at: http://localhost:8001

## Testing Endpoints

### 1. Register a User
```bash
curl -X POST http://localhost:8001/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "password": "securepass123",
    "password_confirm": "securepass123"
  }'
```

Response:
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true,
    "created_at": "2026-03-27T10:00:00Z"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### 2. Login
```bash
curl -X POST http://localhost:8001/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepass123"
  }'
```

### 3. Verify Token
```bash
curl -X POST http://localhost:8001/api/auth/token/verify/ \
  -H "Content-Type: application/json" \
  -d '{
    "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }'
```

### 4. Get User Profile (Authenticated)
```bash
curl -X GET http://localhost:8001/api/auth/me/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### 5. Refresh Token
```bash
curl -X POST http://localhost:8001/api/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }'
```

## Database Schema

### Users Table
```sql
users
├── id (BigAutoField, PK)
├── email (EmailField, UNIQUE)
├── password (CharField, hashed)
├── first_name (CharField)
├── last_name (CharField)
├── is_active (BooleanField)
├── is_staff (BooleanField)
├── is_superuser (BooleanField)
├── created_at (DateTimeField)
└── updated_at (DateTimeField)
```

## Security Best Practices

1. **Password Hashing**: Uses PBKDF2 with 260k iterations (Django default)
2. **JWT Secret**: Change `JWT_SECRET_KEY` in `.env` for production
3. **CORS**: Configured for gateway and frontend only
4. **Token Expiry**: 
   - Access token: 15 minutes (configurable)
   - Refresh token: 7 days (configurable)
5. **Password Validation**: 
   - Minimum 8 characters
   - Common password check
   - Similarity to email check

## Environment Variables

See `.env.example` for all available options.

Key variables:
- `DEBUG`: Set to False in production
- `SECRET_KEY`: Django secret key (change in production)
- `JWT_SECRET_KEY`: JWT signing key (change in production)
- `DB_ENGINE`: Database backend
- `CORS_ALLOWED_ORIGINS`: Allowed frontend origins

## Running Tests

```bash
python manage.py test users
```

## File Structure

```
auth_service/
├── auth_service/              # Django project settings
│   ├── settings.py           # Main configuration
│   ├── urls.py               # URL routing
│   ├── wsgi.py               # WSGI configuration
│   └── asgi.py               # ASGI configuration
├── users/                     # Users app
│   ├── migrations/           # Database migrations
│   ├── models.py             # User model
│   ├── serializers.py        # DRF serializers
│   ├── views.py              # API views
│   ├── urls.py               # App URL routing
│   ├── admin.py              # Django admin config
│   └── tests.py              # Unit tests
├── manage.py                 # Django CLI
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
├── Dockerfile                # Docker image definition
└── README.md                 # This file
```

## Deployment (Docker)

### Build Image
```bash
docker build -t auth-service:latest .
```

### Run Container
```bash
docker run -p 8001:8000 \
  -e DEBUG=False \
  -e SECRET_KEY=your-secret-key \
  --name auth-service \
  auth-service:latest
```

## Troubleshooting

### Migrations Error
```bash
python manage.py makemigrations users
python manage.py migrate
```

### Port Already in Use
```bash
# Change the port in the runserver command
python manage.py runserver 8002
```

### Database Connection Error
- Ensure PostgreSQL is running and `DATABASE_URL` is correct
- Or use SQLite for development (default)

## Future Enhancements

- Email verification for registration
- OTP (One-Time Password) support
- Social authentication (Google, GitHub)
- Rate limiting per user
- Audit logging for authentication events
- OAuth2 support

## Contributing

1. Create a branch for your feature
2. Follow PEP 8 style guide
3. Add tests for new functionality
4. Submit pull request

## License

MIT License
