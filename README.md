# AI-First CRM — HCP Module: Log Interaction Screen

An AI-first CRM module for pharma sales reps to log interactions with Healthcare
Professionals (HCPs) — either through a structured form or a natural-language
chat interface powered by a LangGraph agent.

## Architecture

```
React (Redux) frontend
        │
        ├── Form submit ──────────► FastAPI  /interactions  (plain CRUD)
        │
        └── Chat message ─────────► FastAPI  /chat  ──► LangGraph Agent ──► Groq LLM
                                                              │
                                                              ▼
                                                        5 Tools (below)
                                                              │
                                                              ▼
                                                       Postgres/MySQL DB
```

### The LangGraph Agent

The agent (`backend/app/agent/graph.py`) is a simple loop: the LLM (Groq's
`llama-3.3-70b-versatile`) receives the conversation, decides whether it needs
to call a tool, and if so, the tool executes and its result is fed back to the
LLM so it can respond in natural language. This continues until the LLM has a
final answer for the rep.

> **Note on model choice:** the task brief's specified model, `gemma2-9b-it`,
> was decommissioned by Groq during development. The brief explicitly permits
> `llama-3.3-70b-versatile` as an alternative ("You may also consider
> llama-3.3-70b-versatile for context"), so this project uses that model
> instead. Set `GROQ_MODEL` in `.env` to override.
### The 5 Tools (`backend/app/agent/tools.py`)

1. **log_interaction** — Takes the rep's free-form text, uses the LLM to
   extract structured fields (HCP name, topic, sentiment, next steps), and
   saves a new row to the database.
2. **edit_interaction** — Updates a single field on an already-logged
   interaction (e.g. "actually change the topic to Drug Y").
3. **search_interactions** — Finds past interactions filtered by HCP name
   and/or topic.
4. **summarize_hcp_history** — Pulls all past interactions with a given HCP
   and produces an LLM-generated summary of sentiment trends and recurring
   concerns.
5. **suggest_next_steps** — Given a logged interaction, asks the LLM to
   recommend concrete follow-up actions for the rep.

## Running locally

### 1. Database

Spin up Postgres (or MySQL) locally, and create a database, e.g.:

```bash
createdb hcp_crm
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: add your GROQ_API_KEY (free at https://console.groq.com)
# and your DATABASE_URL

uvicorn app.main:app --reload
```

The API will be live at `http://localhost:8000`. Interactive docs at
`http://localhost:8000/docs`.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`.

## Example chat interactions to try

- `"Met Dr. Sharma today, discussed side effects of Drug X, she wants more
  clinical data before prescribing, follow up in 2 weeks"` → triggers
  **log_interaction**
- `"Change the topic of that last one to Drug Y"` → triggers
  **edit_interaction**
- `"Show me my past interactions with Dr. Sharma"` → triggers
  **search_interactions**
- `"Summarize my history with Dr. Sharma"` → triggers
  **summarize_hcp_history**
- `"What should I do next for that interaction?"` → triggers
  **suggest_next_steps**

## Tech stack

- **Frontend:** React + Redux Toolkit, Google Inter font
- **Backend:** Python, FastAPI
- **AI Agent:** LangGraph
- **LLM:** Groq (`llama-3.3-70b-versatile` — the brief's originally specified
  `gemma2-9b-it` was decommissioned by Groq during development; the brief
  explicitly allows this alternative)
- **Database:** PostgreSQL / MySQL via SQLAlchemy
