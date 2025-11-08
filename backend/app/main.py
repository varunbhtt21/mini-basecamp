"""Main FastAPI application."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.database.connection import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager.

    Handles startup and shutdown events.
    """
    # Startup
    print("🚀 Starting Mini Basecamp Backend...")
    await init_db()
    print("✅ Database initialized")
    print(f"📝 Environment: {settings.APP_ENV}")
    print(f"🔧 Debug mode: {settings.DEBUG}")

    yield

    # Shutdown
    print("👋 Shutting down Mini Basecamp Backend...")
    await close_db()
    print("✅ Database connections closed")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Mini Basecamp API",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "docs": "/api/docs" if settings.DEBUG else "disabled",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return JSONResponse(
        content={
            "status": "healthy",
            "service": settings.APP_NAME,
            "version": settings.APP_VERSION,
        }
    )


# Register routers
from app.routers.user import auth_router, user_router
from app.routers.project import project_router, member_router
from app.routers.todo import todolist_router, todo_router

# Authentication routes
app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"],
)

# User routes
app.include_router(
    user_router,
    prefix="/api/users",
    tags=["Users"],
)

# Project routes
app.include_router(
    project_router,
    prefix="/api/projects",
    tags=["Projects"],
)

# Project member routes
app.include_router(
    member_router,
    prefix="/api/projects",
    tags=["Project Members"],
)

# Todo list routes
app.include_router(
    todolist_router,
    prefix="/api",
    tags=["Todo Lists"],
)

# Todo routes
app.include_router(
    todo_router,
    prefix="/api",
    tags=["Todos"],
)
