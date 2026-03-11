from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routes import users_router
from app.db import create_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup: create database tables
    create_tables()
    yield
    # Shutdown: cleanup if needed


app = FastAPI(
    title="E-commerce Backend API",
    description="电商后台管理系统 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Register routers
app.include_router(users_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to E-commerce Backend API",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
