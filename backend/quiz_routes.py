import datetime
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from .database import get_db
from .models import Student, TopicProgress, QuizResult
from .schemas import (
    QuizGenerateRequest,
    QuizSubmitRequest,
    QuizSubmitResponse,
    QuizQuestionResult
)
from .ai.quiz_service import generate_ai_quiz

router = APIRouter(
    prefix="/quiz",
    tags=["AI Quiz"]
)


@router.post("/generate")
def generate_quiz(data: QuizGenerateRequest):
    try:
        quiz_data = generate_ai_quiz(
            topic=data.topic,
            difficulty=data.difficulty,
            education_level=data.education_level,
            num_questions=5
        )
        return quiz_data
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate quiz: {str(e)}"
        )


@router.post("/submit", response_model=QuizSubmitResponse)
def submit_quiz(data: QuizSubmitRequest, db: Session = Depends(get_db)):
    try:
        user_answers_map = {ans.question_id: ans.selected_option.upper() for ans in data.answers}
        total_questions = len(data.quiz_data)
        correct_count = 0
        results: List[QuizQuestionResult] = []

        for q in data.quiz_data:
            q_id = q.get("question_id")
            question_text = q.get("question", "")
            correct_ans = q.get("correct_answer", "A").upper()
            explanation = q.get("explanation", "Correct choice based on subject fundamentals.")
            user_ans = user_answers_map.get(q_id, "NONE")

            is_correct = (user_ans == correct_ans)
            if is_correct:
                correct_count += 1

            results.append(
                QuizQuestionResult(
                    question_id=q_id,
                    question=question_text,
                    user_answer=user_ans,
                    correct_answer=correct_ans,
                    is_correct=is_correct,
                    explanation=explanation
                )
            )

        score_percentage = round((correct_count / max(total_questions, 1)) * 100, 1)

        # Generate feedback message
        if score_percentage >= 80:
            feedback = "🌟 Outstanding performance! You have demonstrated strong mastery of this topic."
        elif score_percentage >= 60:
            feedback = "👍 Good job! You understand the core fundamentals, but reviewing tricky concepts will help."
        else:
            feedback = "💡 Keep practicing! Review the detailed explanations below and consult your AI Tutor."

        # Save to Database if student_id is valid
        if data.student_id:
            # 1. Save Quiz Result
            quiz_result = QuizResult(
                student_id=data.student_id,
                topic=data.topic,
                difficulty=data.difficulty,
                total_questions=total_questions,
                correct_answers=correct_count,
                score_percentage=score_percentage,
                completed_at=datetime.datetime.utcnow()
            )
            db.add(quiz_result)

            # 2. Update Topic Progress
            progress = db.query(TopicProgress).filter(
                TopicProgress.student_id == data.student_id,
                TopicProgress.topic == data.topic
            ).first()

            if progress:
                # Weighted running average: 60% new score + 40% old score
                progress.score = round((progress.score * 0.4) + (score_percentage * 0.6), 1)
                progress.quizzes_taken += 1
                progress.last_activity = datetime.datetime.utcnow()
            else:
                new_progress = TopicProgress(
                    student_id=data.student_id,
                    topic=data.topic,
                    score=score_percentage,
                    quizzes_taken=1,
                    last_activity=datetime.datetime.utcnow()
                )
                db.add(new_progress)

            db.commit()

        return QuizSubmitResponse(
            topic=data.topic,
            difficulty=data.difficulty,
            total_questions=total_questions,
            correct_answers=correct_count,
            score_percentage=score_percentage,
            feedback=feedback,
            results=results
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit and evaluate quiz: {str(e)}"
        )


@router.get("/progress/{student_id}")
def get_student_progress(student_id: int, db: Session = Depends(get_db)):
    try:
        records = db.query(TopicProgress).filter(TopicProgress.student_id == student_id).all()
        quizzes = db.query(QuizResult).filter(QuizResult.student_id == student_id).order_by(QuizResult.completed_at.desc()).limit(10).all()
        
        # Default topic masteries
        default_topics = {"Java": 70.0, "Python": 65.0, "DBMS": 60.0, "Algorithms": 40.0, "Web Development": 50.0}
        
        for r in records:
            default_topics[r.topic] = r.score

        return {
            "student_id": student_id,
            "topics": default_topics,
            "quizzes_taken": len(quizzes),
            "recent_results": [
                {
                    "topic": q.topic,
                    "difficulty": q.difficulty,
                    "score": q.score_percentage,
                    "date": q.completed_at.strftime("%Y-%m-%d %H:%M") if q.completed_at else ""
                }
                for q in quizzes
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
