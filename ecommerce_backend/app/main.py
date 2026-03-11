from fastapi import FastAPI
from app.routes import users_router

app = FastAPI(
    title="E-commerce Backend API",
    description="电商后台管理系统 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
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
