import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .database import engine, Base
from . import models

from .student_routes import router as student_router
from .tutor_routes import router as tutor_router
from .quiz_routes import router as quiz_router

# Create database tables
from .database import init_db
init_db()

# Seed default demo student if not exists
from .database import SessionLocal
from .models import Student
import bcrypt

try:
    with SessionLocal() as db:
        if not db.query(Student).filter(Student.email == "student@tutor.com").first():
            demo_pw = bcrypt.hashpw("password123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            demo_student = Student(
                name="Demo Student",
                email="student@tutor.com",
                password=demo_pw,
                education_level="B.Tech"
            )
            db.add(demo_student)
            db.commit()
except Exception:
    pass

app = FastAPI(
    title="LLM Based Intelligent Tutoring System",
    description="AI-powered personalized learning system",
    version="1.0.0"
)

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(student_router)
app.include_router(tutor_router)
app.include_router(quiz_router)


@app.get("/health")
def health():
    return {
        "status": "System is running"
    }


@app.get("/favicon.ico")
def favicon():
    from fastapi import Response
    return Response(status_code=204)


# Frontend static files mounting
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

if os.path.exists(FRONTEND_DIR):
    @app.get("/")
    def serve_home():
        login_path = os.path.join(FRONTEND_DIR, "login.html")
        if os.path.exists(login_path):
            return FileResponse(login_path)
        return {"message": "Welcome to LLM Based Intelligent Tutoring System"}

    # Mount static frontend directory at root so login.html, tutor.html, style.css, etc. are directly accessible
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
