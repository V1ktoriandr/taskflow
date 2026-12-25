# TaskFlow

TaskFlow is a containerized client-server task management application.

## Architecture

The application consists of three services:

- Frontend: React and Nginx — web interface.
- Backend: Python and FastAPI — REST API.
- Database: PostgreSQL 16 — persistent task storage.

The services communicate through a Docker Compose network. PostgreSQL data is stored in a persistent Docker volume.

## Requirements

- Docker
- Docker Compose

## Configuration

Create the local environment file:

    cp .env.example .env

Set your own PostgreSQL password in .env.

## Starting the application

Make the startup script executable and run it:

    chmod +x start.sh
    ./start.sh

Alternatively, use Docker Compose directly:

    docker compose up -d --build

## Application URLs

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check API and database health |
| GET | /tasks | Retrieve all tasks |
| POST | /tasks | Create a task |
| PATCH | /tasks/{id}/complete | Mark a task as completed |
| DELETE | /tasks/{id} | Delete a task |

## Stopping the application

    docker compose down

PostgreSQL data is stored in a persistent Docker volume and is not removed by this command.
