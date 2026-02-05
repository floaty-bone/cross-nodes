from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from src.api.v1.api import api_router
from src.config import settings
#redis imports
from src.services.redis_service import redis_service
from contextlib import asynccontextmanager
import logging



from fastapi.openapi.utils import get_openapi
import json

app = FastAPI(
    title="Syntra API",
    description="Backend orchestration engine for Syntra",
    version="1.0.0"
)

# Session middleware (required for OAuth)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:3000",
        "http://localhost:5173"
    ],
    allow_credentials=True,  
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Set-Cookie"],  
)

# Include API routes
app.include_router(api_router)

@app.get("/")
async def root():
    return {
        "message": "Syntra API is running",
        "env": settings.APP_ENV,
        "features": {
            "email_auth": True,
            "google_oauth": True,
            "email_verification": True,
            "httponly_cookies": True  
        }
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

#redis:
logger = logging.getLogger(__name__)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting FastAPI application")
    
    # Test Redis connection on startup
    if not redis_service.health_check():
        logger.error("Redis connection failed on startup")
    else:
        logger.info("Redis connection verified")
    
    yield
    
    # Shutdown
    logger.info("Shutting down FastAPI application")
    if redis_service._redis_conn:
        redis_service._redis_conn.close()

if __name__ == "__main__":
    # generate the OpenAPI JSON
    openapi_schema = get_openapi(
        title="Cortex API",
        version="1.0.0",
        routes=app.routes,
    )

    with open("api_contract.json", "w") as f:
        json.dump(openapi_schema, f, indent=2)