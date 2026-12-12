from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Float, Text, JSON
from sqlalchemy.orm import relationship
from .database import Base

class Exam(Base):
    __tablename__ = "exams_exam"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    passing_score = Column(Float, default=70.0)
    time_limit = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    question = relationship("Question", back_populates="exam", cascade="all, delete-orphan")
    result = relationship("ExamResult", back_populates="exam", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Exam {self.name}>"

class Question(Base):
    __tablename__ = "exams_question"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String(1000), nullable=False)
    points = Column(Float, default=1.0)
    # order = Column(Integer, default=0)
    exam_id = Column(Integer, ForeignKey("exams_exam.id", ondelete="CASCADE"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    exam = relationship("Exam", back_populates="question")
    answers = relationship("Answer", back_populates="question", cascade="all, delete-orphan")
    user_answers = relationship("UserAnswer", back_populates="question")

    def __repr__(self):
        return f"<Question {self.id}: {self.text[:50]}...>"

class Answer(Base):
    __tablename__ = "exams_answer"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String(1000), nullable=False)
    is_correct = Column(Boolean, default=False)
    question_id = Column(Integer, ForeignKey("exams_question.id", ondelete="CASCADE"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    question = relationship("Question", back_populates="answers")

    def __repr__(self):
        return f"<Answer {self.id}: {self.text[:30]}...>"

class ExamResult(Base):
    __tablename__ = "exams_examresult"
    
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String(255))
    exam_id = Column(Integer, ForeignKey("exams_exam.id")) 
    score = Column(Float)
    is_passed = Column(Boolean)
    correct_answers = Column(Integer)
    total_questions = Column(Integer)
    started_at = Column(DateTime, default=datetime.utcnow) 
    submitted_at = Column(DateTime, default=datetime.utcnow)
    incorrect_answers = Column(JSON)

    exam = relationship("Exam", back_populates="result")
    user_answers = relationship("UserAnswer", back_populates="result", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<ExamResult {self.id}: Score {self.score}>"

class UserAnswer(Base):
    __tablename__ = "exams_useranswer"

    id = Column(Integer, primary_key=True, index=True)
    result_id = Column(Integer, ForeignKey("exams_examresult.id", ondelete="CASCADE"))  # Исправлено
    question_id = Column(Integer, ForeignKey("exams_question.id", ondelete="CASCADE"))
    answer_text = Column(String(1000))
    is_correct = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    result = relationship("ExamResult", back_populates="user_answers")
    question = relationship("Question", back_populates="user_answers")

    def __repr__(self):
        return f"<UserAnswer {self.id}: {self.answer_text[:30]}...>"
    
    