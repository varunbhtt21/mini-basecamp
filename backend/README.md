# Mini Basecamp Backend

A collaborative project management platform backend built with FastAPI, SQLite, and SQLAlchemy following Domain-Driven Design (DDD) principles.

## 🎯 Overview

This is the backend service for Mini Basecamp - a simplified Basecamp clone that enables teams to:
- Organize work into projects
- Manage tasks with to-do lists
- Communicate through messages and real-time chat
- Share and manage documents
- Upload and organize files

## 🏗️ Architecture

The project follows **Domain-Driven Design (DDD)** principles with clear separation of concerns:

```
backend/
├── app/
│   ├── models/          # Domain models (DDD)
│   │   ├── shared/      # Shared models, base classes, enums
│   │   ├── user/        # User domain
│   │   ├── project/     # Project domain
│   │   ├── message/     # Message board domain
│   │   ├── todo/        # Todo/Task domain
│   │   ├── doc/         # Document domain
│   │   ├── file/        # File storage domain
│   │   └── chat/        # Chat/messaging domain
│   ├── services/        # Business logic layer
│   ├── routers/         # API route handlers
│   ├── database/        # Database connection
│   ├── core/            # Core configuration
│   └── utils/           # Utility functions
├── tests/               # Test suite
├── docs/                # Documentation
│   └── prd.md          # Product Requirements Document
├── .env.dev            # Development environment
├── .env.example        # Environment template
└── pyproject.toml      # Project configuration
```

## 🚀 Tech Stack

- **Framework**: FastAPI 0.109+
- **Database**: SQLite with SQLAlchemy (async)
- **ORM**: SQLAlchemy 2.0+ (async)
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: Bcrypt (passlib)
- **Validation**: Pydantic v2
- **Package Manager**: UV

## 📋 Prerequisites

- Python 3.11+
- UV package manager (recommended) or pip

### Installing UV

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or via pip
pip install uv
```

## 🛠️ Setup Instructions

### 1. Clone and Navigate

```bash
cd mini-basecamp/backend
```

### 2. Create Virtual Environment

```bash
# Using UV (recommended)
uv venv

# Activate virtual environment
# macOS/Linux:
source .venv/bin/activate

# Windows:
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Using UV
uv pip install -e .

# Or install with dev dependencies
uv pip install -e ".[dev]"

# Using pip (alternative)
pip install -e .
```

### 4. Configure Environment

```bash
# Copy example environment file
cp .env.example .env.dev

# Edit .env.dev with your configuration
# Important: Change the SECRET_KEY in production!
```

### 5. Initialize Database

The database will be automatically created on first run. Tables are created using SQLAlchemy models on startup.

```bash
# Database file will be created at: ./minibasecamp_dev.db
```

### 6. Run the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or with UV
uv run uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/api/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/api/redoc

## 🔧 Development

### Adding Dependencies

```bash
# Add a new package
uv pip install package-name

# Add to pyproject.toml dependencies list
# Then sync environment
uv pip install -e .
```

### Running Tests

```bash
# Install dev dependencies first
uv pip install -e ".[dev]"

# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html
```

### Code Formatting and Linting

```bash
# Format code with Black
black app/

# Lint with Ruff
ruff check app/

# Type checking with mypy
mypy app/
```

### Project Structure Best Practices

#### Domain Models (`app/models/`)
- Each domain has its own folder (user, project, etc.)
- Contains entity models, DTOs (Data Transfer Objects), and domain-specific schemas
- Follow DDD principles: keep domains independent

#### Services (`app/services/`)
- Business logic layer
- One service per domain
- Services should not directly import from other domain services
- Use dependency injection for cross-domain operations

#### Routers (`app/routers/`)
- API endpoint definitions
- Handle HTTP requests/responses
- Thin layer - delegate business logic to services
- Use Pydantic models for validation

#### Example Domain Structure

```python
# app/models/user/entities.py
class User(BaseModel):
    __tablename__ = "users"
    # ... fields

# app/models/user/schemas.py
class UserCreate(BaseSchema):
    email: str
    password: str

class UserResponse(BaseSchema):
    id: int
    email: str

# app/services/user/user_service.py
class UserService:
    async def create_user(self, data: UserCreate) -> User:
        # ... business logic

# app/routers/user/user_router.py
@router.post("/", response_model=UserResponse)
async def create_user(data: UserCreate, service: UserService = Depends()):
    return await service.create_user(data)
```

## 📚 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

### Key Endpoints (to be implemented)

```
Authentication:
  POST   /api/auth/register
  POST   /api/auth/login
  GET    /api/auth/me

Projects:
  GET    /api/projects
  POST   /api/projects
  GET    /api/projects/{id}
  PATCH  /api/projects/{id}
  DELETE /api/projects/{id}

(See docs/prd.md for complete API specification)
```

## 🔐 Security

### Environment Variables

**IMPORTANT**: Never commit `.env.dev` or `.env.prod` files!

Required environment variables:
- `SECRET_KEY`: Strong random key for JWT signing (change in production!)
- `DATABASE_URL`: Database connection string
- `CORS_ORIGINS`: Allowed frontend origins

### Password Security
- Passwords are hashed using bcrypt
- Minimum password requirements enforced
- JWT tokens expire after 24 hours (configurable)

### CORS Configuration
- Configure allowed origins in `.env.dev`
- Restrict origins in production

## 🗄️ Database

### SQLite (Development)
- File-based database: `minibasecamp_dev.db`
- Automatic initialization on startup
- Async support via aiosqlite

### Migrations (Future)
When you need to modify the database schema:

```bash
# Initialize Alembic (first time only)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Database Models

All models inherit from `BaseModel` which provides:
- `id`: Primary key
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

Example:
```python
from app.models.shared.base import BaseModel
from sqlalchemy import Column, String

class User(BaseModel):
    __tablename__ = "users"

    email = Column(String, unique=True, nullable=False)
    full_name = Column(String, nullable=False)
```

## 🧪 Testing

### Test Structure
```
tests/
├── unit/           # Unit tests for services
├── integration/    # Integration tests for APIs
└── conftest.py     # Pytest fixtures
```

### Writing Tests
```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_user():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/users/",
            json={"email": "test@example.com", "password": "Test123"}
        )
        assert response.status_code == 201
```

## 📖 Documentation

- **PRD**: [docs/prd.md](docs/prd.md) - Complete product requirements
- **Architecture**: [claude.md](claude.md) - Development guidelines
- **API Docs**: http://localhost:8000/api/docs (when running)

## 🚢 Deployment

### Production Checklist
- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=false`
- [ ] Configure proper `CORS_ORIGINS`
- [ ] Use production database (PostgreSQL recommended)
- [ ] Set up proper logging
- [ ] Configure file storage (S3 or similar)
- [ ] Set up SSL/HTTPS
- [ ] Configure rate limiting
- [ ] Set up monitoring and error tracking

### Running in Production

```bash
# Install production dependencies only
uv pip install -e .

# Run with production settings
export APP_ENV=production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 🤝 Development Workflow

1. Create feature branch
2. Implement feature following DDD principles
3. Write tests
4. Run tests and linting
5. Create pull request
6. Code review
7. Merge to main

### Coding Standards
- Follow PEP 8 style guide
- Use type hints
- Write docstrings for all functions/classes
- Keep functions small and focused
- Follow DDD principles for domain separation

## 📝 Common Tasks

### Adding a New Domain

1. Create domain folder structure:
```bash
mkdir -p app/models/new_domain
mkdir -p app/services/new_domain
mkdir -p app/routers/new_domain
```

2. Create models:
```python
# app/models/new_domain/entities.py
# app/models/new_domain/schemas.py
```

3. Create service:
```python
# app/services/new_domain/service.py
```

4. Create router:
```python
# app/routers/new_domain/router.py
```

5. Register router in `app/main.py`:
```python
from app.routers.new_domain import router
app.include_router(router, prefix="/api/new-domain", tags=["new-domain"])
```

## 🐛 Troubleshooting

### Common Issues

**Database locked error:**
```bash
# SQLite doesn't handle high concurrency well
# Solution: Use connection pooling or switch to PostgreSQL
```

**Module not found:**
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# Reinstall dependencies
uv pip install -e .
```

**Port already in use:**
```bash
# Change port in command
uvicorn app.main:app --port 8001
```

## 📞 Support

For issues and questions:
- Check the PRD: [docs/prd.md](docs/prd.md)
- Review architecture: [claude.md](claude.md)
- Check API docs: http://localhost:8000/api/docs

## 📄 License

[Your License Here]

## 🎯 Roadmap

### Phase 1 (Current) - Foundation
- [x] Project setup
- [x] Database configuration
- [x] Authentication system
- [ ] User management
- [ ] Project CRUD

### Phase 2 - Core Features
- [ ] Message board
- [ ] Todo lists
- [ ] Document management
- [ ] File storage

### Phase 3 - Real-time Features
- [ ] WebSocket chat
- [ ] Presence indicators
- [ ] Real-time notifications

See [docs/prd.md](docs/prd.md) for complete roadmap.

---

**Built with ❤️ using FastAPI and Domain-Driven Design principles**
