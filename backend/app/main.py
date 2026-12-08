
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.research import router as research_router
from app.api.documents import router as documents_router

from app.core.database import check_database_connection
from app.core.redis_client import check_redis_connection


app = FastAPI(
    title="AI Research Agent Platform",
    description="An AI-powered research assistant platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(research_router)
app.include_router(documents_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Research Agent Platform",
        "status": "Backend is running successfully"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "project": "AI Research Agent Platform"
    }


@app.get("/api/health/database")
def database_health():
    try:
        check_database_connection()
        return {
            "status": "connected",
            "database": "PostgreSQL"
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


@app.get("/api/health/redis")
def redis_health():
    try:
        check_redis_connection()
        return {
            "status": "connected",
            "service": "Redis"
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Redis connection failed"
        )
