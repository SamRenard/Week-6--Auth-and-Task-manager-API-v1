# Week-6--Auth-and-Task-manager-API-v1
# Auth & Task Manager API v1.0

A RESTful Task Manager API built with **FastAPI** and **PostgreSQL**. It allows users to create an account, log in securely, and manage their own tasks through protected API endpoints.

## Features

- User registration and login.
- Secure password hashing with **bcrypt**.
- JWT access-token authentication.
- Protected endpoints that require a valid access token.
- Full task CRUD operations: create, read, update, and delete.
- PostgreSQL database integration.
- Automated tests with **pytest** covering authentication, CRUD operations, and error handling.
- Interactive API documentation provided by FastAPI.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy (if used in this project)
- JWT authentication
- bcrypt password hashing
- pytest

## How It Works

1. A user creates an account by sending a username, email, and password to the registration endpoint.
2. The API hashes the password with bcrypt before storing the user in the database. The original password is never stored as plain text.
3. The user logs in with their credentials. If they are valid, the API returns a JWT access token.
4. The client sends this token in the `Authorization` header when accessing protected endpoints.
5. The API verifies the token and allows the authenticated user to manage their tasks.
6. Each user can access and manage only the tasks that belong to their account.

## Requirements

- Python 3.10 or newer
- PostgreSQL
- pip

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_PROJECT_FOLDER>
```

### 2. Create and activate a virtual environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your own database credentials and secret key:

```env
DATABASE_URL=postgresql://YOUR_USER:YOUR_PASSWORD@localhost:5432/YOUR_DATABASE
SECRET_KEY=YOUR_LONG_RANDOM_SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Do not commit your real `.env` file or secret keys to GitHub.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The API will usually be available at:

```text
http://127.0.0.1:8000
```

> If your FastAPI entry-point is not `app.main:app`, replace it with the import path used in your project.

## API Documentation

When the server is running, open these URLs in your browser:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

These pages let you inspect the available endpoints and send test requests.

## Example API Requests

The examples below use the common route names `/auth/register`, `/auth/login`, and `/tasks`. If your implementation uses different route names or field names, update these examples to match your actual endpoints.

### 1. Register a user

**POST** `/auth/register`

```json
{
  "username": "john",
  "email": "john@example.com",
  "password": "StrongPassword123!"
}
```

Example cURL:

```bash
curl -X POST "http://127.0.0.1:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@example.com","password":"StrongPassword123!"}'
```

### 2. Log in

**POST** `/auth/login`

```json
{
  "username": "john",
  "password": "StrongPassword123!"
}
```

If the credentials are valid, the API returns an access token. The exact response fields depend on the implementation; a typical response looks like this:

```json
{
  "access_token": "<JWT_ACCESS_TOKEN>",
  "token_type": "bearer"
}
```

### 3. Create a task

**POST** `/tasks`

Send the access token in the authorization header:

```text
Authorization: Bearer <JWT_ACCESS_TOKEN>
```

Example request body:

```json
{
  "title": "Finish project README",
  "description": "Document the API and prepare the v1.0 release",
  "completed": false
}
```

### 4. Get all tasks

**GET** `/tasks`

```bash
curl "http://127.0.0.1:8000/tasks" \
  -H "Authorization: Bearer <JWT_ACCESS_TOKEN>"
```

### 5. Update a task

**PUT** `/tasks/{task_id}`

Example request body:

```json
{
  "title": "Finish project README",
  "description": "README completed",
  "completed": true
}
```

### 6. Delete a task

**DELETE** `/tasks/{task_id}`

```bash
curl -X DELETE "http://127.0.0.1:8000/tasks/1" \
  -H "Authorization: Bearer <JWT_ACCESS_TOKEN>"
```

## Running Tests

Run the automated test suite from the project root:

```bash
pytest -v
```

The tests should cover registration, login, token authentication, task CRUD operations, and expected error cases. Make sure all tests pass before creating the release.

## Security Notes

- Passwords are stored as bcrypt hashes, not plain text.
- Protected endpoints require a valid JWT access token.
- Keep the JWT secret key private and use a strong random value.
- Do not upload database passwords, secret keys, or `.env` files to a public repository.

## Version 1.0.0

**Release:** `v1.0.0`

This is the first stable version of the Auth & Task Manager API. It includes user authentication, JWT-protected access, task management operations, PostgreSQL integration, and automated tests.

## License

Add your chosen license here (for example, MIT) if you intend to distribute this project publicly.
