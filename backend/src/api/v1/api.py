from fastapi import APIRouter
from src.api.v1.endpoints import users, auth, jobs, sessions, networks, threads, tools

api_router = APIRouter()

# Include user routes
api_router.include_router(users.router)
api_router.include_router(auth.router)
api_router.include_router(jobs.router)
api_router.include_router(sessions.router)
api_router.include_router(networks.router)
api_router.include_router(threads.router)
api_router.include_router(tools.router)

