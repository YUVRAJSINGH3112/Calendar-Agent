<div align="center">

# Calendar Agent

**AI-powered calendar orchestration through natural language.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-4285F4?logo=googlegemini&logoColor=white)
![Google Calendar](https://img.shields.io/badge/Google%20Calendar-4285F4?logo=googlecalendar&logoColor=white)

A full-stack calendar assistant designed to turn conversational requests into real Google Calendar operations using dynamic tool calling, availability checks and scheduling rules.

</div>

---

## Overview

Calendar Agent simplifies scheduling by allowing users to interact with their calendar through a conversational interface. Instead of manually searching for events, checking availability or moving meetings, users describe what they want in natural language.

The backend uses a LangChain agent powered by Gemini to dynamically select calendar tools. A dedicated service layer handles Google Calendar API operations and scheduling validation, keeping business logic separate from LLM reasoning.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [API Reference](#api-reference)
- [Scheduling Rules](#scheduling-rules)
- [Testing](#testing)
- [Security and Limitations](#security-and-limitations)
- [Project Status](#project-status)
- [Author](#author)

## Features

| Feature | Description |
| --- | --- |
| Natural language scheduling | Interpret conversational requests and relative dates such as tomorrow. |
| Event retrieval | Retrieve events within a requested time range. |
| Availability checking | Query Google Calendar FreeBusy data. |
| Smart slot suggestions | Find available slots for a requested meeting duration. |
| Event creation | Validate meeting times and check conflicts before creating events. |
| Rescheduling | Move existing events while preserving their original duration. |
| Cancellation | Cancel an identified event through the Calendar API. |
| Agentic orchestration | Dynamically select and execute tools without hardcoded intent routing. |
| OAuth 2.0 | Authenticate with Google and refresh access tokens automatically. |
| Conversational UI | Planned frontend for sending requests and displaying results. |
| Execution transparency | Planned API response exposing actual executed tools and structured results. |

## Architecture

```mermaid
flowchart TD
    U[User] --> F[Conversational Frontend]
    F --> A[FastAPI REST API]
    A --> L[LangChain Agent]
    L <--> M[Gemini LLM]
    L --> T[Calendar Tools]
    T --> S[Calendar Service Layer]
    S --> V[Scheduling Validation]
    S --> O[OAuth 2.0 Client]
    O --> G[Google Calendar API v3]
    G -. API results .-> S
    S -. Tool results .-> L
    L -. Structured response .-> A
    A -. JSON .-> F
```

The frontend and REST response layer in this diagram represent the intended full-stack integration.

### Agent workflow

1. The user submits a natural language request.
2. The backend provides the current date, time and timezone to the agent.
3. Gemini selects the appropriate tool or asks for missing information.
4. The tool delegates execution to the calendar service.
5. The service validates scheduling constraints and communicates with Google Calendar.
6. The agent interprets the tool result and generates a response grounded in the actual operation.

### Available tools

| Tool | Responsibility |
| --- | --- |
| `get_events` | Retrieve events in a time range. |
| `check_availability` | Check whether a time range is occupied. |
| `find_free_slots` | Calculate available meeting slots. |
| `create_event` | Create a validated calendar event. |
| `reschedule_event` | Update an existing event's timing. |
| `delete_event` | Cancel an existing event. |

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | Conversational web UI (framework to be finalized) |
| Backend | Python, FastAPI, Uvicorn |
| AI orchestration | LangChain, LangGraph runtime |
| LLM | Google Gemini via `langchain-google-genai` |
| Calendar integration | Google Calendar API v3 |
| Authentication | Google OAuth 2.0 |
| Validation | Pydantic, Python datetime and zoneinfo |
| Configuration | python-dotenv |
| Persistence | Google Calendar; no separate application database required |

## Project Structure

Current backend modules and proposed full-stack layout:

```text
calendar-agent/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── calendar_agent.py
│   │   │   └── prompts.py
│   │   ├── services/
│   │   │   ├── calendar_service.py
│   │   │   └── google_auth.py
│   │   ├── tools/
│   │   │   └── calendar_tools.py
│   │   ├── config.py
│   │   ├── test_calendar.py
│   │   └── main.py              # planned API entry point
│   ├── .env.example
│   └── requirements.txt
├── frontend/                    # planned web client
├── .gitignore
└── README.md
```

If the backend has not yet been moved into `backend/`, execute the backend commands from the existing project root containing `app/`.

## Getting Started

### 1. Prerequisites

- Python 3.10+ (development tested with Python 3.13)
- Git
- Google Cloud project and Google account
- Gemini API key
- Frontend runtime and package manager once the frontend stack is finalized

### 2. Backend setup

Clone your repository, then open the backend directory (or current project root).

```bash
python -m venv venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source venv/bin/activate
```

```bash
pip install -r requirements.txt
```

### 3. Google Calendar configuration

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project and enable Google Calendar API.
3. Configure the OAuth consent screen and add your Google account as a test user if using External / Testing mode.
4. Create an OAuth client ID of type **Desktop app**.
5. Download the OAuth client JSON and save it locally as `credentials.json`.
6. Create a dedicated test calendar in Google Calendar and copy its Calendar ID from Settings → Integrate calendar.
7. Ensure the OAuth account has write access to that calendar.

Required OAuth scopes:

```text
https://www.googleapis.com/auth/calendar.events
https://www.googleapis.com/auth/calendar.calendarlist.readonly
https://www.googleapis.com/auth/calendar.freebusy
```

### 4. Environment variables

Create a local `.env` file using the following template. Obtain the Gemini key from [Google AI Studio](https://aistudio.google.com/apikey).

```env
GOOGLE_API_KEY=your_gemini_api_key
LLM_MODEL=gemini-3.5-flash-lite
GOOGLE_CALENDAR_ID=your_calendar_id
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_TOKEN_PATH=token.json
```

Use a Gemini model available to your account. OAuth credentials and the Gemini API key serve different purposes.

### 5. Initial authorization and agent test

```bash
python -m app.test_calendar
```

On the first calendar operation, a browser opens for Google OAuth consent. Select the account with access to the dedicated calendar. The application saves a local token and reuses it on subsequent requests. If scopes change, remove the old local token and authorize again.

### 6. Start the full-stack application

Once the planned FastAPI entry point is implemented:

```bash
uvicorn app.main:app --reload
```

Default backend URL: `http://localhost:8000`  
Interactive API documentation: `http://localhost:8000/docs`

The frontend should be configured to use the backend URL and submit requests to `/api/v1/chat`. Frontend installation and start commands will be documented once its framework and scripts are finalized.

## API Reference

The following is the intended REST contract; endpoint implementation and integration testing are pending.

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Service health check. |
| POST | `/api/v1/chat` | Execute a natural language calendar request. |

### POST `/api/v1/chat`

Request body:

```json
{
  "message": "Find three available 30-minute meeting slots tomorrow.",
  "timezone": "Asia/Kolkata"
}
```

Illustrative successful response:

```json
{
  "success": true,
  "message": "Here are three available meeting slots.",
  "data": {
    "slots": [
      {"start": "2026-12-23T09:00:00+05:30", "end": "2026-12-23T09:30:00+05:30"},
      {"start": "2026-12-23T09:30:00+05:30", "end": "2026-12-23T10:00:00+05:30"},
      {"start": "2026-12-23T10:00:00+05:30", "end": "2026-12-23T10:30:00+05:30"}
    ]
  },
  "tools_executed": ["find_free_slots"]
}
```

Illustrative conflict response:

```json
{
  "success": false,
  "message": "The requested slot is busy. Please choose an alternative.",
  "data": {
    "alternative_slots": [
      {"start": "2026-12-23T14:00:00+05:30", "end": "2026-12-23T14:30:00+05:30"}
    ]
  },
  "tools_executed": ["create_event"]
}
```

Tool history should be derived from actual execution, not generated by the LLM. The final payload mapping and error status codes must be verified against the implemented API.

### Example prompts

- What meetings do I have tomorrow?
- Am I available tomorrow between 2 PM and 3 PM?
- Find three free 30-minute slots next Monday.
- Schedule a technical interview tomorrow at 11 AM for 30 minutes.
- Move my technical interview to 2 PM.
- Cancel my technical interview tomorrow.

## Scheduling Rules

Current service-layer design:

- Working days: Monday–Friday; working hours: 09:00–18:00 in the requested timezone.
- New meetings cannot be scheduled in the past or span multiple days.
- Start time must precede end time, and timestamps must include timezone offsets.
- Creation and rescheduling check for conflicts before writing to the calendar.
- Rescheduling preserves duration and excludes the event being moved from conflict checks.
- Free-slot suggestions return up to three alternatives for the requested date.

The agent is instructed to ask for clarification when an event is ambiguous and to cancel only on explicit user intent. These prompt-level safeguards are not a substitute for deterministic authorization or confirmation controls.

## Testing

Run the existing test module to exercise the agent or individual service functions:

```bash
python -m app.test_calendar
```

Once the REST API is available, use Postman or Swagger UI to send the example requests above. Verify calendar changes directly in the dedicated Google Calendar.

| Scenario | Expected behavior |
| --- | --- |
| Empty calendar | Return available slots. |
| Busy time range | Return busy intervals. |
| Valid creation | Return the actual Google event ID. |
| Conflicting creation | Reject and suggest alternatives. |
| Rescheduling | Preserve duration and update event timing. |
| Cancellation | Report success only after API confirmation. |
| Ambiguous event | Ask for clarification without modifying the calendar. |
| Invalid time or timezone | Return a meaningful validation error. |
| Google API or LLM failure | Return a safe error without claiming success. |

Use future dates and a dedicated test calendar for write-operation tests.

## Security and Limitations

Never commit credentials or generated tokens. Recommended `.gitignore` entries:

```gitignore
.env
.env.*
!.env.example
credentials.json
token.json
venv/
.venv/
__pycache__/
*.pyc
node_modules/
.next/
dist/
```

- The current OAuth flow is intended for a local, single-calendar setup; public multi-user authentication and token storage require additional design.
- External OAuth apps in Testing mode can have refresh tokens expire after seven days.
- The current agent is stateless between requests; persistent conversational memory is not implemented.
- Calendar event pagination, comprehensive error handling and stronger cancellation safeguards remain to be completed.
- Availability checks and calendar writes are separate operations; concurrent changes may introduce conflicts.
- Rescheduling currently supports timed events, not all-day events.
- Calendar content should be treated as untrusted data rather than agent instructions.

## Project Status

- [x] Google Calendar OAuth integration and token reuse
- [x] Calendar service operations
- [x] LangChain tool definitions
- [x] Gemini agent integration and free-slot agent test
- [ ] Structured agent response and actual tool execution history
- [ ] FastAPI chat and health endpoints
- [ ] Frontend implementation and integration
- [ ] Error handling, pagination and edge-case testing
- [ ] End-to-end verification and deployment documentation

## Author

**Yuvraj Singh** — AI Engineer & Full-Stack Developer

[GitHub](https://github.com/YUVRAJSINGH3112) · [LinkedIn](https://www.linkedin.com/in/yuvraj-singh-2b4a28280)

---

Built with Python, FastAPI, LangChain and Google Gemini.

If you find this project useful, consider giving it a ⭐ on GitHub.