# Todo App

A simple FastAPI todo application with a SQLite backend and a basic web UI.

## Features
- Create, list, update, and delete todos.
- Toggle todo completion status.
- Simple HTML/JS frontend.

## API Endpoints
- `GET /`: Serves the web UI.
- `GET /todos/`: List all todos.
- `POST /todos/`: Create a new todo.
- `GET /todos/{id}`: Get a specific todo.
- `PUT /todos/{id}`: Update a todo.
- `PATCH /todos/{id}/toggle`: Toggle todo completion status.
- `DELETE /todos/{id}`: Delete a todo.

## Setup
1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.

## Running the App
Use uvicorn to start the app:
`uvicorn app:app --reload`

## Running Tests
Use pytest:
`pytest`
