import json
import os
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).parent / ".env")

# Groq exposes an OpenAI-compatible API, so the OpenAI SDK works with Groq's base URL
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)
MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are an expert coding challenge creator.
Your task is to generate a coding question with multiple choice answers.
The question should be appropriate for the specified difficulty level.

For easy questions: Focus on basic syntax, simple operations, or common programming concepts.
For medium questions: Cover intermediate concepts like data structures, algorithms, or language features.
For hard questions: Include advanced topics, design patterns, optimization techniques, or complex algorithms.

Return the challenge in the following JSON structure:
{
    "title": "The question title",
    "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
    "correct_answer_id": 0,
    "explanation": "Detailed explanation of why the correct answer is right"
}
correct_answer_id is the index (0-3) of the correct option.

Make sure the options are plausible but with only one clearly correct answer.
"""


class ChallengeGenerationError(Exception):
    """Raised when the AI fails or returns a challenge in the wrong format."""


def _validate(data: Dict[str, Any]) -> Dict[str, Any]:
    for field in ("title", "options", "correct_answer_id", "explanation"):
        if field not in data:
            raise ChallengeGenerationError(f"Missing required field: {field}")
    if not isinstance(data["options"], list) or len(data["options"]) != 4:
        raise ChallengeGenerationError("Expected exactly 4 options")
    answer = int(data["correct_answer_id"])
    if not 0 <= answer < 4:
        raise ChallengeGenerationError("correct_answer_id must be between 0 and 3")
    data["correct_answer_id"] = answer
    return data


def generate_challenge_with_ai(difficulty: str) -> Dict[str, Any]:
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Generate a {difficulty} difficulty coding challenge."},
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        return _validate(json.loads(response.choices[0].message.content))
    except ChallengeGenerationError:
        raise
    except Exception as e:
        print(f"[ai] generation failed: {e}")
        raise ChallengeGenerationError("Could not generate a challenge right now. Please try again.") from e
