# ⚡ CodeCraft: AI Coding Challenge Generator

A full-stack web app that generates multiple-choice coding challenges with an LLM. Pick a difficulty, answer the question, and get instant feedback with an explanation. Every challenge is saved to your personal history.

**Live demo:** _add your link here_

## Features
- **AI-generated challenges** at easy, medium and hard levels, using an LLM through the Groq API
- **Instant feedback:** correct and wrong answers are highlighted, with an explanation
- **Sign-in with Clerk:** the backend verifies every request's JWT
- **Challenge history** for each user, stored in SQLite
- **Daily quota** of 50 challenges per user, which resets every 24 hours
- **Validated AI output:** the backend checks the JSON shape, and a failed generation doesn't use up quota

## Tech stack
| Layer | Tools |
|---|---|
| Frontend | React 19, Vite, React Router, Clerk |
| Backend | Python, FastAPI, SQLAlchemy, SQLite |
| AI | Groq API (OpenAI-compatible) with an open-source LLM, JSON mode |
| Auth | Clerk (JWT verification on the backend) |

## How it works
1. The user signs in with Clerk, and the React app gets a session token.
2. Clicking **Generate** sends `POST /api/generate-challenge` with the token in the `Authorization` header.
3. FastAPI verifies the token with Clerk, then checks and resets the user's daily quota.
4. The backend asks the LLM for a challenge in JSON mode and validates the result.
5. The challenge is saved with SQLAlchemy, the quota goes down by one, and the challenge is returned to the UI.

### API endpoints
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/generate-challenge` | Generate and save a new challenge (`{"difficulty": "easy"}`) |
| `GET` | `/api/my-history` | The signed-in user's past challenges |
| `GET` | `/api/quota` | Remaining challenges for today |
| `GET` | `/health` | Health check |

## Project structure
```
backend/
  server.py              # starts the API with uvicorn
  src/
    app.py               # FastAPI app and CORS
    ai_generator.py      # LLM prompt, call and validation
    utils.py             # Clerk JWT verification
    routes/challenge.py  # API endpoints
    databases/models.py  # SQLAlchemy tables
    databases/db.py      # database queries and quota logic
frontend/
  src/
    App.jsx              # routes
    auth/                # Clerk sign-in and sign-up
    challenge/           # challenge generator and MCQ component
    history/             # history page
    utils/api.js         # authenticated fetch helper
```

## Run it locally

You need Python 3.14+, [uv](https://docs.astral.sh/uv/), Node.js, a [Clerk](https://clerk.com) app and a [Groq](https://console.groq.com) API key.

### Backend
```bash
cd backend
cp src/.env.example src/.env      # then fill in your keys
uv sync
uv run python server.py           # http://localhost:8000
```

### Frontend
```bash
cd frontend
cp .env.example .env              # then add your Clerk publishable key
npm install
npm run dev                       # http://localhost:5173
```

### Environment variables
| File | Variable | Description |
|---|---|---|
| `backend/src/.env` | `CLERK_SECRET_KEY` | Clerk secret key |
| | `JWT_KEY` | Optional. Clerk JWT public key, for faster token checks |
| | `GROQ_API_KEY` | Groq API key |
| | `FRONTEND_ORIGINS` | Optional. Comma-separated frontend URLs (defaults to localhost) |
| `frontend/.env` | `VITE_CLERK_PUBLISHABLE_KEY` | Clerk publishable key |
| | `VITE_API_URL` | Backend URL (default `http://localhost:8000`) |
