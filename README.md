# AI Research Agent Platform

An AI-powered research platform that automates web research, collects and analyzes information, and generates structured research reports using AI agents.

## Project Overview

The AI Research Agent Platform helps users perform research by entering a question and allowing an AI-powered agent to collect relevant information, analyze evidence, and generate a research report.

The application provides a web interface for managing research tasks, tracking progress, viewing generated reports, and working with uploaded documents.

## Key Features

- **User Authentication:** User registration and login.
- **AI Research Agent:** Processes user research questions.
- **Automated Research:** Uses research tools to collect and analyze information.
- **Research Reports:** Generates structured reports in Markdown.
- **Live Progress Tracking:** Displays research task progress.
- **Research History:** Allows users to view previous research tasks.
- **Document Management:** Supports document uploads and document search.
- **Background Processing:** Uses Redis Queue for research task execution.
- **Task Management:** Supports viewing and cancelling research tasks.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Vector Database Support | pgvector |
| Background Queue | Redis, RQ |
| AI and Research | Python-based AI agent |
| Database Migrations | Alembic |
| API Documentation | FastAPI / Swagger UI |
| Containerization | Docker Compose |

## System Architecture

1. The user enters a research question through the React frontend.
2. The frontend sends the request to the FastAPI backend.
3. The backend creates a research task and stores it in PostgreSQL.
4. Redis Queue manages background research processing.
5. The AI agent uses available research tools to collect and analyze information.
6. The report generator prepares the final research report.
7. The frontend displays task progress and the generated report.

## Project Structure

```text
AI-Research-Agent-Platform/
│
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── tools/
│   │   └── workers/
│   ├── migrations/
│   ├── requirements.txt
│   └── alembic.ini
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   ├── package.json
│   └── vite.config.ts
│
├── docker-compose.yml
├── package.json
├── package-lock.json
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following:

- Python 3.12 or compatible version
- Node.js and npm
- Docker and Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/pdrashti439-lang/AI-Research-Agent-Platform.git

cd AI-Research-Agent-Platform
```

### 2. Start Database and Redis

```bash
docker compose up -d
```

### 3. Configure Backend

```bash
cd backend

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

Create the backend environment file using the provided example:

```bash
cp .env.example .env
```

Configure the required database connection, JWT settings, and AI service settings in `backend/.env` according to your local setup.

Never upload the real `.env` file to GitHub.

### 4. Run Database Migrations

```bash
alembic upgrade head
```

### 5. Start Backend Server

From the backend directory:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Backend API:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

### 6. Start Background Worker

Open another terminal:

```bash
cd backend

source venv/bin/activate

rq worker research
```

Keep the worker running to process research tasks.

### 7. Run Frontend

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Frontend application:

http://localhost:5173

## Research Workflow

1. Register or log in to the application.
2. Open the research dashboard.
3. Enter a research question.
4. Select the available research mode.
5. Start the research task.
6. Monitor the live progress.
7. View the generated research report.
8. Access previous tasks through Research History.

## API Documentation

The backend provides REST API endpoints for authentication, research tasks, and document management.

Interactive API documentation is available at:

http://127.0.0.1:8000/docs

## Security

- Environment variables are stored in local `.env` files.
- Sensitive configuration files are excluded through `.gitignore`.
- Authentication is handled using JWT.
- User-specific research tasks are managed through the backend.

## Future Enhancements

- Improved research accuracy and source verification.
- Advanced document-based question answering.
- More AI research tools.
- Enhanced report export options.
- Improved research visualization and analytics.

## Author

**Drashti Patel**

GitHub: https://github.com/pdrashti439-lang

## License

This project is developed for academic and educational purposes.
