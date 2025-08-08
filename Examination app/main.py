from pydantic import BaseModel
from typing import List

# Admin login model
class AdminLogin(BaseModel):
    username: str
    password: str

# Student registration model
class StudentRegister(BaseModel):
    name: str
    email: str
    password: str

# Student login model
class StudentLogin(BaseModel):
    email: str
    password: str

# Question model
class Question(BaseModel):
    topic: str
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str

# Quiz submission model
class QuizSubmission(BaseModel):
    student_id: int
    topic: str
    answers: List[str]
    questions: List[int]