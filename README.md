
# AgentFlow AI – Intelligent Desktop Automation Assistant

AgentFlow AI is an AI-powered desktop automation prototype that allows users to perform file-management tasks using natural-language commands.

Instead of manually organizing files, users can enter a command, review the AI-generated execution plan, and approve or reject the operations before execution.

## Problem Statement

Managing files manually can be time-consuming and repetitive. AgentFlow AI simplifies desktop file organization through natural-language interaction and controlled automation.

## Solution

AgentFlow AI converts user instructions into structured automation plans. It validates the proposed operations and executes approved file-management actions within a restricted demo workspace.

## Key Features

- Natural-language command input.
- AI-assisted automation planning using Google Gemini.
- Preview of proposed operations before execution.
- User approval and rejection mechanism.
- Automatic file organization based on file extensions.
- Create folders and files.
- Move files within the demo workspace.
- Path validation and workspace restrictions.
- Execution verification and status reporting.

## Technology Stack

- Python
- FastAPI
- Google Gemini API
- React.js
- JavaScript
- Vite
- HTML and CSS
- Git and GitHub

## Project Architecture

Frontend (React)
       |
       v
FastAPI Backend
       |
       v
AI Planning (Google Gemini)
       |
       v
Plan Validation
       |
       v
User Approval
       |
       v
File Operations
       |
       v
Execution Verification

## Project Structure

agentic-workflows/
├── backend/
│   ├── main.py
│   ├── planner.py
│   └── file_tools.py
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── demo_workspace/
├── README.md
└── .gitignore

## How to Run the Project

### 1. Clone the repository

git clone https://github.com/suyashghuge-27/AgentFlow-AI.git

### 2. Backend Setup

cd AgentFlow-AI/backend

python -m venv venv

Windows:

venv\Scripts\activate

Install dependencies:

pip install fastapi uvicorn python-dotenv google-genai

Create a .env file inside backend and add:

GEMINI_API_KEY=your_gemini_api_key

Start the backend:

uvicorn main:app --reload --host 127.0.0.1 --port 8000

### 3. Frontend Setup

Open another terminal:

cd AgentFlow-AI/frontend

npm install

npm run dev

Open the local frontend URL displayed in the terminal.

## Safety

- File operations are restricted to the demo workspace.
- Absolute paths and parent-directory traversal are rejected.
- Existing destination files are not overwritten.
- Users must approve an execution plan before operations run.
- Operations are verified after execution.

## Project Status

Working prototype demonstrating AI-assisted desktop file automation with user approval and controlled file operations.

## Repository

https://github.com/suyashghuge-27/AgentFlow-AI
