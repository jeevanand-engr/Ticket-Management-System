from ipaddress import ip_address

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.requests import Request
from sqlalchemy.exc import SQLAlchemyError

from .database.connection import check_database_connection
from .routes.categories import router as categories_router
from .routes.tickets import router as tickets_router
from .routes.users import router as users_router


app = FastAPI(
    title="Team Ticket Management System",
    description=(
        "Backend API for AMS support ticket management. "
        "Development-only routes must not be exposed publicly."
    ),
    version="0.1.0",
)

app.include_router(categories_router)
app.include_router(tickets_router)
app.include_router(users_router)


@app.middleware("http")
async def restrict_to_loopback(request: Request, call_next):
    peer_host = request.client.host if request.client else None
    try:
        loopback = ip_address(peer_host).is_loopback
    except ValueError:
        loopback = False

    if not loopback:
        return JSONResponse(
            status_code=403,
            content={"detail": "Development API is accessible only via loopback"},
        )
    return await call_next(request)


@app.get("/")
def root():
    return {
        "application": "Team Ticket Management System",
        "message": "Backend API is running",
        "status": "ok",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "team-ticket-manager-backend",
    }


@app.get("/health/database")
def database_health_check():
    try:
        check_database_connection()
    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={"database": "unavailable"},
        )

    return {"database": "connected"}