import json
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..ai_generator import ChallengeGenerationError, generate_challenge_with_ai
from ..databases.db import (
    create_challenge,
    create_challenge_quota,
    get_challenge_quota,
    get_user_challenges,
    reset_quota_if_needed,
)
from ..databases.models import get_db
from ..utils import authenticate_and_get_user_details

router = APIRouter()


class ChallengeRequest(BaseModel):
    difficulty: Literal["easy", "medium", "hard"]

    model_config = {"json_schema_extra": {"example": {"difficulty": "easy"}}}


def _get_fresh_quota(db: Session, user_id: str):
    quota = get_challenge_quota(db, user_id) or create_challenge_quota(db, user_id)
    return reset_quota_if_needed(db, quota)


def _serialize(challenge):
    return {
        "id": challenge.id,
        "difficulty": challenge.difficulty,
        "title": challenge.title,
        "options": json.loads(challenge.options),
        "correct_answer_id": challenge.correct_answer_id,
        "explanation": challenge.explanation,
        "timestamp": challenge.date_created.isoformat(),
    }


@router.post("/generate-challenge")
async def generate_challenge(request: ChallengeRequest, request_obj: Request, db: Session = Depends(get_db)):
    user_id = authenticate_and_get_user_details(request_obj)["user_id"]

    quota = _get_fresh_quota(db, user_id)
    if quota.quota_remaining <= 0:
        raise HTTPException(status_code=429, detail="Quota exhausted")

    try:
        challenge_data = generate_challenge_with_ai(request.difficulty)
    except ChallengeGenerationError as e:
        # The AI failed: tell the user and don't use up their quota
        raise HTTPException(status_code=502, detail=str(e))

    new_challenge = create_challenge(
        db=db,
        difficulty=request.difficulty,
        created_by=user_id,
        title=challenge_data["title"],
        options=json.dumps(challenge_data["options"]),
        correct_answer_id=challenge_data["correct_answer_id"],
        explanation=challenge_data["explanation"],
    )

    quota.quota_remaining -= 1
    db.commit()

    return _serialize(new_challenge)


@router.get("/my-history")
async def my_history(request: Request, db: Session = Depends(get_db)):
    user_id = authenticate_and_get_user_details(request)["user_id"]
    return {"challenges": [_serialize(c) for c in get_user_challenges(db, user_id)]}


@router.get("/quota")
async def get_quota(request: Request, db: Session = Depends(get_db)):
    user_id = authenticate_and_get_user_details(request)["user_id"]
    quota = _get_fresh_quota(db, user_id)
    return {
        "user_id": quota.user_id,
        "quota_remaining": quota.quota_remaining,
        "last_reset_date": quota.last_reset_date.isoformat(),
    }
