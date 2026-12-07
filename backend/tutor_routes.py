from fastapi import APIRouter, HTTPException

from .schemas import TutorQuestion
from .ai_tutor import ask_tutor


router = APIRouter(
    prefix="/tutor",
    tags=["AI Tutor"]
)


@router.post("/ask")
def ask_ai_tutor(data: TutorQuestion):

    try:

        answer = ask_tutor(
            data.question,
            data.education_level
        )

        return {
            "question": data.question,
            "answer": answer
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )