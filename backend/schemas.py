from typing import List, Optional
from pydantic import BaseModel, EmailStr
import datetime


# Student Schemas
class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    education_level: str = "B.Tech"


class StudentLogin(BaseModel):
    email: EmailStr
    password: str


class StudentResponse(BaseModel):
    id: int
    name: str
    email: str
    education_level: str

    class Config:
        from_attributes = True


# Chat / AI Tutor Schemas
class ChatMessageItem(BaseModel):
    role: str
    content: str


class TutorChatRequest(BaseModel):
    student_id: Optional[int] = None
    question: str
    education_level: str = "B.Tech"
    mode: str = "explainer"  # 'explainer' or 'socratic'
    history: Optional[List[ChatMessageItem]] = []


class TutorChatResponse(BaseModel):
    question: str
    answer: str
    mode: str


# Alias for TutorQuestion
TutorQuestion = TutorChatRequest


# Quiz Schemas
class QuizOption(BaseModel):
    id: str  # 'A', 'B', 'C', 'D'
    text: str


class QuizQuestion(BaseModel):
    question_id: int
    question: str
    options: List[QuizOption]
    explanation: Optional[str] = None


class QuizGenerateRequest(BaseModel):
    student_id: Optional[int] = None
    topic: str  # e.g., 'Python', 'Java', 'DBMS', 'Algorithms', 'Web Development'
    difficulty: str = "Intermediate"  # 'Beginner', 'Intermediate', 'Advanced'
    education_level: str = "B.Tech"


class QuizGenerateResponse(BaseModel):
    topic: str
    difficulty: str
    questions: List[QuizQuestion]


class QuizAnswerItem(BaseModel):
    question_id: int
    selected_option: str


class QuizSubmitRequest(BaseModel):
    student_id: int
    topic: str
    difficulty: str
    answers: List[QuizAnswerItem]
    quiz_data: List[dict]


class QuizQuestionResult(BaseModel):
    question_id: int
    question: str
    user_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str


class QuizSubmitResponse(BaseModel):
    topic: str
    difficulty: str
    total_questions: int
    correct_answers: int
    score_percentage: float
    feedback: str
    results: List[QuizQuestionResult]


# Progress & Analytics Schemas
class TopicProgressItem(BaseModel):
    topic: str
    score: float
    quizzes_taken: int
    last_activity: Optional[datetime.datetime] = None


class StudentDashboardStats(BaseModel):
    student_name: str
    education_level: str
    overall_mastery: float
    quizzes_completed: int
    topics_progress: List[TopicProgressItem]
    ai_recommendation: str