import os
from pathlib import Path

from clerk_backend_api import AuthenticateRequestOptions, Clerk
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv(Path(__file__).parent / ".env")

clerk_sdk = Clerk(bearer_auth=os.getenv("CLERK_SECRET_KEY"))

# Frontend URLs whose Clerk tokens are accepted (same list as CORS)
AUTHORIZED_PARTIES = os.getenv(
    "FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174"
).split(",")


def _verify(request, jwt_key):
    return clerk_sdk.authenticate_request(
        request,
        AuthenticateRequestOptions(
            authorized_parties=AUTHORIZED_PARTIES,
            jwt_key=jwt_key,
        ),
    )


def authenticate_and_get_user_details(request):
    """Verify the Clerk JWT sent by the frontend and return the user's ID.

    1) Fast check with JWT_KEY (verifies the token locally, no network call).
    2) If that fails, check again using CLERK_SECRET_KEY.
    """
    jwt_key = os.getenv("JWT_KEY")
    attempts = [jwt_key, None] if jwt_key else [None]
    problems = []

    for key in attempts:
        try:
            request_state = _verify(request, key)
        except Exception as e:
            problems.append(str(e))
            continue
        if request_state.is_signed_in:
            return {"user_id": request_state.payload.get("sub")}
        problems.append(request_state.message or "not signed in")

    print(f"[auth] rejected request: {problems}")
    raise HTTPException(status_code=401, detail=f"Invalid token: {problems[0]}")
