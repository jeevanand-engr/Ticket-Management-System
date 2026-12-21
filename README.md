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

Milestone 1: In Progress

Completed:
- GitHub repository created
- GitHub Codespaces configured
- Development environment verified
- Initial project structure created
- Git ignore configuration

Next:
- Complete README configuration
- Commit initial project setup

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

Detailed backend, frontend, and database setup instructions
will be added as each milestone is implemented.

## License

Internal development project.