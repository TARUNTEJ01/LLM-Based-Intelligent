from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import bcrypt

from .database import get_db
from .models import Student
from .schemas import StudentCreate, StudentLogin


router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


# -------------------------------
# STUDENT REGISTRATION
# -------------------------------

@router.post("/register")
def register_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):

    # Check whether email already exists
    existing_student = db.query(Student).filter(
        Student.email == student.email
    ).first()

    if existing_student:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Hash password
    password_hash = bcrypt.hashpw(
        student.password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    # Create student
    new_student = Student(
        name=student.name,
        email=student.email,
        password=password_hash,
        education_level=student.education_level
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student registered successfully",
        "student_id": new_student.id
    }


# -------------------------------
# STUDENT LOGIN
# -------------------------------

@router.post("/login")
def login_student(
    student: StudentLogin,
    db: Session = Depends(get_db)
):

    # Find student by email
    existing_student = db.query(Student).filter(
        Student.email == student.email
    ).first()

    # Student doesn't exist
    if not existing_student:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Check password
    password_correct = bcrypt.checkpw(
        student.password.encode("utf-8"),
        existing_student.password.encode("utf-8")
    )

    if not password_correct:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "message": "Login successful",
        "student_id": existing_student.id,
        "name": existing_student.name,
        "email": existing_student.email,
        "education_level": existing_student.education_level
    }