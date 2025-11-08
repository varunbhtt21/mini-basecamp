# Backend Setup Guide

Complete setup guide for the Mini Basecamp backend.

## 📦 Quick Start

### 1. Install UV Package Manager

UV is a fast Python package installer and resolver written in Rust.

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or via pip
pip install uv
```

### 2. Create Virtual Environment

```bash
cd mini-basecamp/backend

# Create virtual environment
uv venv

# Activate it
# macOS/Linux:
source .venv/bin/activate

# Windows:
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install all dependencies
uv pip install -e .

# Or with development dependencies
uv pip install -e ".[dev]"
```

### 4. Set Up Environment Variables

```bash
# Copy example file
cp .env.example .env.dev

# The default .env.dev is ready to use for local development
# For production, you MUST change the SECRET_KEY!
```

### 5. Run the Server

```bash
# Option 1: Using the run script
python run_dev.py

# Option 2: Using uvicorn directly
uvicorn app.main:app --reload

# Option 3: Using UV
uv run uvicorn app.main:app --reload
```

The server will start at http://localhost:8000

Visit http://localhost:8000/api/docs for API documentation.

## 🔧 Detailed Setup

### Project Structure Overview

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application
│   ├── core/                      # Core configuration
│   │   ├── config.py             # Settings management
│   │   └── security.py           # Auth utilities
│   ├── database/                  # Database layer
│   │   └── connection.py         # SQLAlchemy setup
│   ├── models/                    # Domain models (DDD)
│   │   ├── shared/               # Base classes, enums
│   │   ├── user/                 # User domain
│   │   ├── project/              # Project domain
│   │   ├── message/              # Message domain
│   │   ├── todo/                 # Todo domain
│   │   ├── doc/                  # Document domain
│   │   ├── file/                 # File domain
│   │   └── chat/                 # Chat domain
│   ├── services/                  # Business logic
│   ├── routers/                   # API endpoints
│   └── utils/                     # Utilities
├── tests/                         # Test suite
├── docs/                          # Documentation
├── uploads/                       # File uploads
├── .env.dev                       # Dev environment
├── .env.example                   # Environment template
├── pyproject.toml                 # Dependencies
└── README.md                      # Main documentation
```

### Understanding the Architecture

#### Domain-Driven Design (DDD)

The project follows DDD principles with clear domain separation:

**Domains:**
- **User**: Authentication, user management
- **Project**: Project creation and management
- **Message**: Message board, announcements
- **Todo**: Task lists and tasks
- **Doc**: Document creation and editing
- **File**: File storage and management
- **Chat**: Real-time messaging

**Layers:**
1. **Models** (`app/models/`): Data structures and DTOs
2. **Services** (`app/services/`): Business logic
3. **Routers** (`app/routers/`): API endpoints

#### Benefits of DDD
- **Maintainability**: Each domain is independent
- **Scalability**: Easy to scale individual domains
- **Debugging**: Issues are isolated to specific domains
- **Testing**: Can test domains in isolation

### Environment Variables Explained

```bash
# Environment
APP_ENV=development              # development or production

# Application
APP_NAME=Mini Basecamp Dev       # Application name
APP_VERSION=0.1.0                # Version
DEBUG=true                       # Enable debug mode

# Server
HOST=0.0.0.0                     # Bind to all interfaces
PORT=8000                        # Port number

# Database
DATABASE_URL=sqlite+aiosqlite:///./minibasecamp_dev.db

# Security
SECRET_KEY=your-secret-key       # CHANGE THIS IN PRODUCTION!
ALGORITHM=HS256                  # JWT algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=1440 # Token expiry (24 hours)

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# File Upload
MAX_UPLOAD_SIZE=52428800         # 50 MB in bytes
UPLOAD_DIR=./uploads             # Upload directory

# WebSocket
WS_HEARTBEAT_INTERVAL=30         # Heartbeat interval in seconds
```

### Database Setup

The backend uses SQLite with async support via `aiosqlite`.

**Automatic Initialization:**
The database and tables are automatically created when you first run the application.

**Database Location:**
- Development: `./minibasecamp_dev.db`
- Production: Configured via `DATABASE_URL`

**Manual Table Creation:**
```python
# Tables are created automatically by app/main.py on startup
# Using: await init_db()
```

### Development Workflow

#### 1. Creating a New Feature

```bash
# Create a new branch
git checkout -b feature/user-authentication

# Implement following DDD structure:
# 1. Create models in app/models/user/
# 2. Create service in app/services/user/
# 3. Create router in app/routers/user/
# 4. Register router in app/main.py

# Test your changes
pytest

# Format code
black app/

# Commit
git commit -m "Add user authentication"
```

#### 2. Adding Dependencies

```bash
# Add package using UV
uv pip install package-name

# Update pyproject.toml
# Add to dependencies list under [project]

# Sync environment
uv pip install -e .

# Update requirements.txt
uv pip freeze > requirements.txt
```

#### 3. Creating a New Domain

Let's create a "Notification" domain as an example:

**Step 1: Create directory structure**
```bash
mkdir -p app/models/notification
mkdir -p app/services/notification
mkdir -p app/routers/notification
```

**Step 2: Create models**
```python
# app/models/notification/entities.py
from sqlalchemy import Column, String, Boolean, Integer, ForeignKey
from app.models.shared.base import BaseModel

class Notification(BaseModel):
    __tablename__ = "notifications"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(String(500), nullable=False)
    read = Column(Boolean, default=False)
```

**Step 3: Create schemas**
```python
# app/models/notification/schemas.py
from pydantic import BaseModel

class NotificationCreate(BaseModel):
    user_id: int
    title: str
    message: str

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    read: bool

    model_config = {"from_attributes": True}
```

**Step 4: Create service**
```python
# app/services/notification/notification_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notification.entities import Notification

class NotificationService:
    async def create_notification(
        self, db: AsyncSession, data: NotificationCreate
    ) -> Notification:
        notification = Notification(**data.dict())
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        return notification
```

**Step 5: Create router**
```python
# app/routers/notification/notification_router.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.connection import get_db

router = APIRouter()

@router.post("/", response_model=NotificationResponse)
async def create_notification(
    data: NotificationCreate,
    db: AsyncSession = Depends(get_db)
):
    service = NotificationService()
    return await service.create_notification(db, data)
```

**Step 6: Register router**
```python
# app/main.py
from app.routers.notification.notification_router import router as notification_router

app.include_router(
    notification_router,
    prefix="/api/notifications",
    tags=["notifications"]
)
```

### Testing

#### Running Tests

```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_users.py

# Run with verbose output
pytest -v
```

#### Writing Tests

```python
# tests/test_users.py
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_user():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/users/register",
            json={
                "email": "test@example.com",
                "password": "Test123!",
                "full_name": "Test User"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
```

### Code Quality

#### Formatting with Black

```bash
# Format all code
black app/

# Check without modifying
black --check app/

# Format specific file
black app/main.py
```

#### Linting with Ruff

```bash
# Lint all code
ruff check app/

# Auto-fix issues
ruff check --fix app/

# Lint specific file
ruff check app/main.py
```

#### Type Checking with mypy

```bash
# Type check all code
mypy app/

# Type check specific file
mypy app/main.py
```

### Common Issues and Solutions

#### Issue: ModuleNotFoundError

```bash
# Solution: Ensure virtual environment is activated
source .venv/bin/activate

# Reinstall dependencies
uv pip install -e .
```

#### Issue: Database is locked

```bash
# SQLite doesn't handle concurrent writes well
# Solution 1: Use smaller connection pool
# Solution 2: Switch to PostgreSQL for production
```

#### Issue: CORS errors in browser

```bash
# Solution: Add frontend origin to CORS_ORIGINS in .env.dev
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

#### Issue: Port 8000 already in use

```bash
# Solution: Use different port
uvicorn app.main:app --port 8001

# Or kill existing process
# macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Performance Optimization

#### Database Queries

```python
# Use eager loading to avoid N+1 queries
from sqlalchemy.orm import selectinload

query = select(Project).options(selectinload(Project.members))
```

#### Async Operations

```python
# Use async operations for I/O
async def create_user(data):
    # Database operations are async
    user = await db.execute(...)

    # File operations should be async
    async with aiofiles.open('file.txt', 'w') as f:
        await f.write('data')
```

### Security Best Practices

1. **Never commit .env files** - Use .env.example as template
2. **Change SECRET_KEY** in production - Use strong random key
3. **Validate all inputs** - Use Pydantic models
4. **Hash passwords** - Never store plain text
5. **Use HTTPS** in production
6. **Limit CORS origins** - Don't use "*" in production
7. **Rate limiting** - Add rate limiting for APIs
8. **SQL injection** - Use parameterized queries (SQLAlchemy does this)

### Deployment Checklist

- [ ] Change SECRET_KEY to strong random value
- [ ] Set DEBUG=false
- [ ] Configure production database (PostgreSQL)
- [ ] Set CORS_ORIGINS to production frontend URL
- [ ] Set up proper logging
- [ ] Configure file storage (S3)
- [ ] Set up SSL/HTTPS
- [ ] Add rate limiting
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Set up CI/CD

## 📚 Additional Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **SQLAlchemy Docs**: https://docs.sqlalchemy.org/
- **Pydantic Docs**: https://docs.pydantic.dev/
- **UV Docs**: https://github.com/astral-sh/uv

## 🎯 Next Steps

1. ✅ Backend setup complete
2. [ ] Implement User authentication (Phase 1)
3. [ ] Implement Project CRUD (Phase 1)
4. [ ] Implement Message Board (Phase 2)
5. [ ] Implement Todo Lists (Phase 2)
6. [ ] Implement Docs & Files (Phase 3)
7. [ ] Implement Real-time Chat (Phase 4)

See [prd.md](prd.md) for detailed implementation roadmap.

---

**Happy coding! 🚀**
