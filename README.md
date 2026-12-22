# Team Ticket Management System

An internal web application for managing AMS support team tickets.

## Project Overview

The Team Ticket Management System is designed to automate
ticket detection, workload-based assignment, task tracking,
and Excel tracker synchronization.

The application will support multiple teammates through
a browser-based interface.

## Key Features

- Automatic ticket detection from Outlook
- Weighted workload-based ticket assignment
- Teammate availability management
- Ticket lifecycle tracking
- Personalized teammate dashboards
- Administrator dashboard
- Assignment and status history
- Microsoft Teams notifications
- Automatic Excel tracker synchronization

## Technology Stack

### Frontend
- React
- TypeScript
- Modern responsive UI

### Backend
- Python
- FastAPI
- SQLAlchemy
- Alembic

### Database
- PostgreSQL

### Microsoft 365 Integrations
- Outlook
- Microsoft Teams
- Excel Online
- Microsoft Entra ID

### Development Environment
- GitHub Codespaces
- Visual Studio Code
- Git and GitHub
- Docker

## Project Structure

- backend/ : FastAPI backend
- frontend/ : React application
- integrations/ : Microsoft 365 integrations
- database/ : Database configuration
- docs/ : Project documentation

## Development Milestones

1. Project setup and development environment
2. PostgreSQL database and FastAPI backend
3. Database models and REST APIs
4. Weighted automatic assignment engine
5. Teammate login and availability management
6. Teammate dashboard
7. Ticket Start and Complete functionality
8. Admin dashboard and workload analytics
9. Outlook email integration
10. Teams notifications
11. Excel tracker synchronization
12. Testing, security and deployment

## Current Development Status

Milestone 1: Complete
Milestone 2: Complete

Completed:
- GitHub repository created
- GitHub Codespaces configured
- Development environment verified
- Initial project structure created
- Git ignore configuration
- PostgreSQL 17 Docker setup
- SQLAlchemy database connection
- FastAPI application and database health endpoint

Next:
- Database models and REST APIs

## Development Principles

- Use mock data during initial development.
- Never hardcode credentials.
- Use PostgreSQL as the primary database.
- Implement concurrency-safe ticket assignment.
- Maintain audit history for ticket changes.
- Prevent duplicate ticket creation.
- Implement retryable Excel synchronization.
- Use Microsoft Entra ID for production authentication.
- Integrate Microsoft 365 services only after permissions are approved.

## Setup Instructions

### PostgreSQL with Docker

The repository root `.env` file supplies the PostgreSQL credentials and database
name used by Docker Compose. It is not committed to Git.

Example variable names:

```text
POSTGRES_DB=<database-name>
POSTGRES_USER=<database-user>
POSTGRES_PASSWORD=<database-password>
```

Start PostgreSQL:

```bash
docker compose up -d postgres
docker compose ps postgres
```

Stop PostgreSQL without deleting the container or development volume:

```bash
docker compose stop postgres
```

Restart PostgreSQL:

```bash
docker compose start postgres
docker compose ps postgres
```

Do not use `docker compose down -v` or delete the PostgreSQL volume during
normal development.

### Python virtual environment

From the repository root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The `.venv/` directory is ignored by Git.

### Run the FastAPI backend

From the `backend/` directory:

```bash
cd backend
source .venv/bin/activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The API will be available at `http://127.0.0.1:8000`.

### API endpoints

| Method | Path | HTTP 200 response | HTTP 503 response |
|---|---|---|---|
| GET | `/` | Application status and welcome message | N/A |
| GET | `/health` | General service health | N/A |
| GET | `/health/database` | `{"database":"connected"}` | `{"database":"unavailable"}` |

Verify the database connection:

```bash
curl -i http://127.0.0.1:8000/health/database
```

A successful PostgreSQL connection returns HTTP 200. A stopped or unavailable
PostgreSQL service returns HTTP 503 without exposing credentials or database
exception details.

## Microsoft 365 Integrations

Microsoft 365 integrations are not yet implemented. Outlook, Microsoft Teams,
Excel Online, and Microsoft Entra ID are planned for later milestones.

## License

Internal development project.