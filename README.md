# AI Thesis Assistant

A Level 2 AI-powered web application for thesis support. The app lets a user upload thesis-related material, ask follow-up questions in a multi-turn chat, rewrite text in a formal academic style, generate quiz questions, and summarize research content.

## Project Description

This application helps students work with thesis material more effectively. Users can upload a PDF or text file, ask questions about the content, request concise summaries, rewrite paragraphs in academic tone, and generate study questions from the same session.

## Self-Assessed Complexity Level

**Level 2 — Intermediate**

Why it fits Level 2:
- It supports **multi-turn conversation memory**.
- It supports **file upload and processing**.
- It has **multiple assistant modes** with different system prompt behavior.
- It includes **frontend-backend communication** and a real **LLM API integration**.

## Architecture Overview

**React frontend → FastAPI backend → Gemini API**

- The **React frontend** provides the interface for chat, mode selection, and file upload.
- The **FastAPI backend** manages session state, file extraction, prompt selection, and calls the Gemini model.
- The **Gemini API** generates responses based on the chosen mode and prior conversation.
- Uploaded files are parsed on the backend and included as context for later requests in the same session.

## Technical Choices

- **React + Vite** for a simple, fast frontend development experience.
- **FastAPI** for a lightweight Python backend with clear REST endpoints.
- **google-generativeai** for easy Gemini integration.
- **pypdf** for extracting text from uploaded PDFs.
- **In-memory session storage** for simplicity during local demo development.

These choices were made to keep the project realistic, clearly explainable in an exam, and achievable within the time limits of the capstone.

## Features

- Multi-turn chat memory per session
- Four AI modes:
  - Explain
  - Rewrite academically
  - Quiz me
  - Summarize
- Upload `.pdf`, `.txt`, or `.md` files
- Use uploaded document as context in later prompts
- Reset conversation button

## Setup and Running Instructions

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd ai-thesis-assistant
```

### 2. Start the backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create an environment file:

```bash
cp .env.example .env
```

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_real_key_here
```

Run the backend:

```bash
uvicorn main:app --reload
```

The backend runs at:

```text
http://127.0.0.1:8000
```

### 3. Start the frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at:

```text
http://127.0.0.1:5173
```

## API Endpoints

- `GET /` — health check
- `POST /chat` — send chat message and receive model response
- `POST /upload?session_id=...` — upload a document for session context
- `POST /reset` — clear chat history for a session
- `GET /session/{session_id}` — inspect current session state

## Demo Video Structure (for your 3-minute submission)

### First ~1 minute: Show the app in use
- Open the frontend
- Upload a thesis-related file
- Ask for a summary
- Switch mode to "Rewrite academically"
- Paste a paragraph and show the rewritten output
- Switch mode to "Quiz me" and generate study questions

### Remaining ~2 minutes: Show the code
- Show `frontend/src/App.jsx` for UI logic
- Show `backend/main.py` for session state and API routes
- Show the Gemini integration in `call_gemini()`
- Explain how uploaded file content becomes context for future chat requests

## Known Limitations

- Session memory is stored **in memory only**, so restarting the backend clears conversations.
- Uploaded document handling is basic and only supports readable text from `.pdf`, `.txt`, and `.md` files.
- There is no authentication or database.
- There is no streaming response support yet.
- Large PDFs may be truncated because only a limited amount of extracted content is included in prompts.
- The app does not verify factual accuracy or citations in generated answers.
- For public deployment, the app would need user accounts, persistent storage, rate limiting, logging, improved error handling, and stronger security around file uploads.

## What Would Need to Change for Production Use

- Replace in-memory storage with a database
- Add authentication and per-user access control
- Store files securely using cloud storage
- Add validation, moderation, and better file parsing
- Add streaming responses for better UX
- Add observability, logging, and retry logic
- Introduce token management and prompt-size controls
- Add tests and deployment configuration

## AI Tools Used

Example transparency statement:

- Used ChatGPT to help generate the starter project structure, README, and UI/backend boilerplate.
- Used AI assistance to refine prompts and improve code organization.
- Manually reviewed and tested the generated code before submission.

## Suggested GitHub Folder Structure

```text
ai-thesis-assistant/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── uploads/
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       └── styles.css
└── README.md
```

## Submission Checklist

Before submitting to Moodle:

- [ ] Add all team member names and student IDs
- [ ] Push the code to GitHub
- [ ] Record the 3-minute demo video
- [ ] Confirm the video link is accessible
- [ ] Test the setup instructions on a clean terminal
- [ ] Double-check the Known Limitations section
