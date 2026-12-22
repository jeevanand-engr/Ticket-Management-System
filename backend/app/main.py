from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from .database.connection import check_database_connection


app = FastAPI(
    title="Team Ticket Management System",
    description="Backend API for AMS support ticket management",
    version="0.1.0",
)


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