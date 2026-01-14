# AI Development Rules for Cortech Talent Backend

## 🎯 Architecture Overview

This Django REST Framework project follows enterprise-grade patterns with **cookie-based authentication** for maximum security. All AI assistants working on this codebase MUST follow these rules strictly.

---

## 🏗️ Project Structure Rules

### 1. Application Organization
```
apps/
├── core/           # Shared utilities, base classes, mixins
├── users/          # User authentication and profile management
└── [feature]/      # Each feature in its own app
    ├── api/        # API-specific code (views, serializers, filters)
    ├── models.py   # Database models
    ├── services.py # Business logic layer
    ├── selectors.py # Data retrieval layer (read operations)
    ├── tasks.py    # Async tasks (Celery)
    ├── tests/      # Comprehensive tests
    └── urls.py     # URL routing
```

### 2. Layer Separation (MANDATORY)
- **Models**: Only database schema and model methods
- **Serializers**: Only data validation and transformation
- **Views**: Only request/response handling and permissions
- **Services**: Business logic and write operations
- **Selectors**: Complex queries and read operations
- **Tasks**: Async/background jobs

**❌ NEVER put business logic in views or serializers**
**✅ ALWAYS use services for business logic**

---

## 🔐 Authentication & Security Rules

### Cookie-Based Authentication
- **NO JWT tokens in response bodies or localStorage**
- **ALWAYS use HttpOnly, Secure, SameSite cookies**
- **Session-based authentication with custom backends**
- **CSRF protection enabled for all state-changing operations**

### Security Configuration Requirements
```python
# MANDATORY settings for production
SESSION_COOKIE_SECURE = True          # HTTPS only
SESSION_COOKIE_HTTPONLY = True        # No JavaScript access
SESSION_COOKIE_SAMESITE = 'Lax'       # CSRF protection
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Lax'
SECURE_SSL_REDIRECT = True            # Force HTTPS
SECURE_HSTS_SECONDS = 31536000        # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'
```

### Authentication Endpoints
- `POST /api/v1/auth/register/` - Create account (returns user data, sets session cookie)
- `POST /api/v1/auth/login/` - Login (sets session cookie, returns user data)
- `POST /api/v1/auth/logout/` - Logout (clears session cookie)
- `GET /api/v1/auth/user/` - Get current user (requires auth cookie)
- `PATCH /api/v1/auth/user/` - Update profile
- `POST /api/v1/auth/password/change/` - Change password

**✅ ALWAYS return user data in response body (not tokens)**
**❌ NEVER expose tokens in any API response**

---

## 📝 Code Style & Standards

### 1. Naming Conventions
- **Views**: `UserRegistrationView`, `ArticleListView`
- **Serializers**: `UserSerializer`, `ArticleDetailSerializer`
- **Services**: `create_user()`, `update_article()`
- **Selectors**: `get_user_by_email()`, `list_active_articles()`
- **Models**: PascalCase (`User`, `Article`)
- **Variables**: snake_case (`user_email`, `is_active`)

### 2. Imports Order (isort with black profile)
```python
# Standard library
import os
from datetime import datetime

# Django
from django.conf import settings
from django.contrib.auth import get_user_model

# Third-party
from rest_framework import status
from rest_framework.response import Response

# Local
from apps.core.mixins import CustomMixin
from .models import User
from .serializers import UserSerializer
from .services import create_user
```

### 3. Docstrings (MANDATORY)
```python
def create_user(email: str, password: str, **kwargs) -> User:
    """
    Create a new user account with secure password hashing.
    
    Args:
        email: User's email address (will be normalized)
        password: Plain text password (will be hashed)
        **kwargs: Additional user fields
        
    Returns:
        User: Created user instance
        
    Raises:
        ValidationError: If email already exists or invalid data
    """
    pass
```

---

## 🔧 Service & Selector Pattern

### Services (Write Operations)
```python
# apps/users/services.py
from django.db import transaction
from .models import User

@transaction.atomic
def create_user(*, email: str, password: str, first_name: str, last_name: str) -> User:
    """Create a new user with validation."""
    user = User.objects.create_user(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name
    )
    # Send welcome email (async task)
    # from .tasks import send_welcome_email
    # send_welcome_email.delay(user.id)
    return user
```

### Selectors (Read Operations)
```python
# apps/users/selectors.py
from django.db.models import QuerySet
from .models import User

def get_active_users() -> QuerySet[User]:
    """Get all active users."""
    return User.objects.filter(is_active=True)

def get_user_by_email(email: str) -> User:
    """Get user by email (case-insensitive)."""
    return User.objects.get(email__iexact=email)
```

### Views (Thin Controllers)
```python
# apps/users/api/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services import create_user
from .serializers import UserRegistrationSerializer

class UserRegistrationView(APIView):
    """User registration endpoint."""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Business logic in service
        user = create_user(**serializer.validated_data)
        
        # Set session cookie (login user)
        login(request, user)
        
        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED
        )
```

---

## 🛡️ Security Best Practices

### 1. Input Validation
- **ALWAYS validate user input** in serializers
- **Use Django validators** (`validate_email`, custom validators)
- **Sanitize HTML content** if accepting rich text
- **Limit file upload sizes** and validate MIME types

### 2. Query Protection
```python
# ✅ GOOD - Parameterized queries
User.objects.filter(email=user_email)

# ❌ BAD - SQL injection risk
User.objects.raw(f"SELECT * FROM users WHERE email = '{user_email}'")
```

### 3. Password Security
- **Minimum 8 characters**
- **Use Django's password validation**
- **Never log or expose passwords**
- **Hash with default Django hasher** (PBKDF2)

### 4. Permission Checks
```python
# Always check permissions in views
from rest_framework.permissions import IsAuthenticated

class ArticleDetailView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        obj = get_object_or_404(Article, pk=self.kwargs['pk'])
        self.check_object_permissions(self.request, obj)
        return obj
```

### 5. Rate Limiting
```python
# Use django-ratelimit or DRF throttling
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}
```

---

## 🧪 Testing Requirements

### 1. Test Coverage
- **Minimum 80% coverage** (enforced in pytest config)
- **Test all services and selectors**
- **Test API endpoints**
- **Test edge cases and error handling**

### 2. Test Structure
```python
# tests/test_services.py
import pytest
from apps.users.services import create_user

@pytest.mark.django_db
class TestUserServices:
    def test_create_user_success(self):
        """Test successful user creation."""
        user = create_user(
            email='test@example.com',
            password='SecurePass123',
            first_name='John',
            last_name='Doe'
        )
        assert user.email == 'test@example.com'
        assert user.check_password('SecurePass123')
    
    def test_create_user_duplicate_email(self):
        """Test user creation with duplicate email."""
        create_user(email='test@example.com', ...)
        with pytest.raises(ValidationError):
            create_user(email='test@example.com', ...)
```

### 3. Factories
```python
# Use factory_boy for test data
import factory
from apps.users.models import User

class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
    
    email = factory.Sequence(lambda n: f'user{n}@example.com')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
```

---

## 🚀 API Design Rules

### 1. URL Structure
```
/api/v1/
├── auth/              # Authentication
├── users/             # User management
├── [resource]/        # RESTful resources
│   ├── GET            # List (with pagination)
│   ├── POST           # Create
│   ├── /{id}/         # Detail operations
│   │   ├── GET        # Retrieve
│   │   ├── PUT/PATCH  # Update
│   │   └── DELETE     # Delete
```

### 2. Response Format
```python
# Success response
{
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe"
}

# List response (paginated)
{
    "count": 100,
    "next": "http://api.example.com/api/v1/users/?page=2",
    "previous": null,
    "results": [...]
}

# Error response
{
    "detail": "Authentication credentials were not provided.",
    "code": "not_authenticated"
}

# Validation error
{
    "email": ["This field is required."],
    "password": ["This password is too short."]
}
```

### 3. HTTP Status Codes
- `200 OK` - Successful GET, PUT, PATCH
- `201 Created` - Successful POST
- `204 No Content` - Successful DELETE
- `400 Bad Request` - Validation errors
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Permission denied
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## 🗄️ Database Rules

### 1. Migrations
```bash
# ALWAYS create migrations after model changes
python manage.py makemigrations
python manage.py migrate

# Name migrations descriptively
python manage.py makemigrations --name add_email_verification_field
```

### 2. Model Best Practices
```python
class Article(models.Model):
    # Use explicit field types
    title = models.CharField(max_length=255, db_index=True)
    content = models.TextField()
    
    # Timestamps (ALWAYS include)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Soft delete (prefer over hard delete)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'articles'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['deleted_at']),
        ]
    
    def __str__(self):
        return self.title
```

### 3. QuerySet Optimization
```python
# ✅ GOOD - Use select_related and prefetch_related
articles = Article.objects.select_related('author').prefetch_related('tags')

# ✅ GOOD - Use only() for specific fields
users = User.objects.only('id', 'email', 'first_name')

# ❌ BAD - N+1 queries
for article in Article.objects.all():
    print(article.author.name)  # Queries database each time!
```

---

## 🔄 Middleware Order (CRITICAL)

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Static files
    'corsheaders.middleware.CorsMiddleware',       # CORS
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'apps.core.middleware.CustomAuthenticationMiddleware',  # Custom
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.core.middleware.RequestLoggingMiddleware',  # Logging
]
```

---

## 📦 Dependency Management (Poetry)

### Adding New Dependencies
```bash
# Add production dependency
poetry add package-name

# Add with version constraint
poetry add "package-name>=1.0.0,<2.0.0"

# Add development dependency
poetry add --group dev package-name

# Add production-only dependency
poetry add --group prod package-name
```

### Updating Dependencies
```bash
# Update all dependencies (within constraints)
poetry update

# Update specific package
poetry update package-name

# Check for outdated packages
poetry show --outdated
```

### Dependency Rules
1. **ALWAYS use semantic versioning** (`^1.0.0` for minor/patch updates)
2. **Use `poetry add`**, never manually edit pyproject.toml dependencies
3. **Commit poetry.lock** to version control (ensures reproducible builds)
4. **Test after updating** dependencies
5. **Document why** the dependency is needed in commit message
6. **Group dependencies** appropriately (main, dev, prod)

---

## 🔍 Code Review Checklist

Before submitting code, verify:
- [ ] Business logic is in services, not views
- [ ] All functions have docstrings
- [ ] Tests are written and passing (80%+ coverage)
- [ ] No hardcoded secrets or credentials
- [ ] Migrations are created and applied
- [ ] Security best practices followed
- [ ] Cookie-based auth used (no JWT in responses)
- [ ] CSRF protection enabled
- [ ] Input validation present
- [ ] Error handling implemented
- [ ] Code follows black + isort formatting
- [ ] No SQL injection vulnerabilities
- [ ] No XSS vulnerabilities
- [ ] Rate limiting configured

---

## 🚨 CRITICAL DON'TS

1. **NEVER disable CSRF protection** without explicit security review
2. **NEVER commit secrets** to version control
3. **NEVER use `DEBUG=True` in production**
4. **NEVER trust user input** without validation
5. **NEVER use string formatting in SQL queries**
6. **NEVER store passwords in plain text**
7. **NEVER expose internal error details** to users
8. **NEVER use `objects.get()` without try/except** in views
9. **NEVER use mutable default arguments** in functions
10. **NEVER skip migrations**

---

## 📚 Additional Resources

- Django Security: https://docs.djangoproject.com/en/stable/topics/security/
- DRF Best Practices: https://www.django-rest-framework.org/
- OWASP Top 10: https://owasp.org/www-project-top-ten/

---

**Last Updated**: January 2026
**Maintained By**: Senior Development Team
**Version**: 2.0
