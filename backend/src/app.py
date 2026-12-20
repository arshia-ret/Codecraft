import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import challenge

# Comma-separated list of frontend URLs allowed to call this API
FRONTEND_ORIGINS = os.getenv(
    "FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174"
).split(",")

app = FastAPI(title="CodeCraft API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(challenge.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
