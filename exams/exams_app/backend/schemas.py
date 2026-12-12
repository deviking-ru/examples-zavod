from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class ExamSubmission(BaseModel):
    user_name: str = Field(..., min_length=1, max_length=255, description="Имя пользователя")
    answers: Dict[int, List[str]] = Field(..., description="Ответы пользователя в формате {question_id: [ответы]}")
    started_at: datetime  
    submitted_at: datetime    

class AnswerBase(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    is_correct: bool = Field(default=False)

class AnswerCreate(AnswerBase):
    pass

class Answer(AnswerBase):
    id: int
    question_id: int

    class Config:
        from_attributes = True

class QuestionBase(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    points: float = Field(default=1.0, ge=0.1, le=10.0)

class QuestionCreate(QuestionBase):
    answers: List[AnswerBase] = Field(..., min_items=1)

class Question(QuestionBase):
    id: int
    exam_id: int
    answers: List[Answer]
    created_at: datetime

    class Config:
        from_attributes = True

class ExamBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    passing_score: float = Field(default=70.0, ge=0.0, le=100.0)
    time_limit: Optional[int] = Field(None, ge=0, description="Лимит времени в минутах")

class ExamCreate(ExamBase):
    pass

class Exam(ExamBase):
    id: int
    created_at: datetime
    updated_at: datetime
    questions: List[Question] = []
    is_active: bool

    class Config:
        from_attributes = True

class ExamResultDetail(BaseModel):
    question_id: int
    is_correct: bool
    correct_answers: List[int]
    user_answers: List[int]
    
class ExamResultBase(BaseModel):
    user_name: str = Field(..., min_length=1, max_length=255)
    exam_id: int
    score: float = Field(..., ge=0.0, le=100.0)
    is_passed: bool
    correct_answers: int = Field(..., ge=0)
    total_questions: int = Field(..., ge=1)
    time_taken: Optional[float] = Field(None, ge=0.0, description="Время прохождения в минутах")
    incorrect_answers: Optional[List[dict]]

class ExamResultCreate(ExamResultBase):
    pass

class ExamResultResponse(ExamResultBase):
    id: int
    started_at: datetime 
    submitted_at: datetime
    details: List[ExamResultDetail]
    time_limit: Optional[int] = Field(None, description="Лимит времени экзамена в минутах")
    passing_score: float = Field(..., description="Проходной балл")

    class Config:
        from_attributes = True
        # orm_mode = True

