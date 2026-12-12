from fastapi import FastAPI, Depends, HTTPException, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from ..core import logger

from .database import SessionLocal, engine
from . import models, schemas


logger.info("Запускаем FastApi...")
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# logger.info("Создаем таблицы, если они не созданы...")
# models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# @app.get("/exams/", response_model=List[schemas.Exam])
# def get_exams(db: Session = Depends(get_db)):
#     res_exam = db.query(models.Exam).all()
#     return res_exam

# @app.get("/")
# def root():
#     return {"message": "Welcome to Exams API"}

@app.get("/exams/api/")
def root():
    return {"message": "API работает!", "status": "OK"}

@app.get("/exams/", response_model=List[schemas.Exam])
def get_exams(db: Session = Depends(get_db)):
    try:
        res_exam = db.query(models.Exam).filter(models.Exam.is_active == True).all()
        logger.info(f"Found {len(res_exam)} active exams")
        print(f"Found {len(res_exam)} active exams")
        return res_exam
    except Exception as e:
        logger.error(f"Error fetching exams: {e}")
        print(f"Error fetching exams: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    
    
@app.get("/exams/{exam_id}/questions/", response_model=List[schemas.Question])
def get_exam_questions(exam_id: int, db: Session = Depends(get_db)):
    try:
        exam = db.query(models.Exam)\
            .filter(models.Exam.id == exam_id)\
            .first()
            
        if not exam:
            raise HTTPException(status_code=404, detail="Exam not found")

        questions = db.query(models.Question)\
            .filter(models.Question.exam_id == exam_id)\
            .options(joinedload(models.Question.answers))\
            .all()

        return questions

    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Database error: {str(e)}"
        )

@app.post("/exams/{exam_id}/submit/", response_model=schemas.ExamResultResponse)
def submit_exam(
    exam_id: int, 
    submission: schemas.ExamSubmission,
    db: Session = Depends(get_db)
):

    try:
        exam = db.query(models.Exam).options(
            joinedload(models.Exam.question)
            .joinedload(models.Question.answers)
        ).filter(models.Exam.id == exam_id).first()

        if not exam:
            raise HTTPException(status_code=404, detail="Exam not found")

        # Валидация структуры вопросов
        exam_questions = {q.id: q for q in exam.question}
        user_questions = submission.answers.keys()

        missing = set(exam_questions.keys()) - user_questions
        extra = set(user_questions) - exam_questions.keys()

        if missing or extra:
            raise HTTPException(
                status_code=400,
                detail=f"Question mismatch. Missing IDs: {missing}, Extra IDs: {extra}"
            )

        # Обработка ответов
        result_details = []
        correct_count = 0
        incorrect_answers = []

        for q_id, question in exam_questions.items():
            # Получаем ID ответов пользователя
            user_answer_ids = [int(ans) for ans in submission.answers.get(q_id, [])]
            
            # Получаем ID правильных ответов для текущего вопроса
            correct_answer_ids = [
                a.id for a in question.answers if a.is_correct
            ]
            
            # Проверяем, совпадают ли ответы
            is_correct = (
                len(user_answer_ids) == len(correct_answer_ids) and
                set(user_answer_ids) == set(correct_answer_ids)
            )
            
            correct_count += int(is_correct)
            

            result_details.append(
                schemas.ExamResultDetail(
                    question_id=q_id,
                    is_correct=is_correct,
                    correct_answers=correct_answer_ids,  # ID правильных ответов
                    user_answers=user_answer_ids,        # ID ответов пользователя
                )
            )  
            
            # Сохраняем неправильные ответы
            if not is_correct:
                incorrect_answers.append({
                    "question_id": q_id,
                    "question_text": question.text,
                    "user_answer": [a.text for a in question.answers if a.id in user_answer_ids],
                    "correct_answer": [a.text for a in question.answers if a.id in correct_answer_ids],
                })                  

        # Расчет результатов
        total = len(exam_questions)
        score = round((correct_count / total * 100) if total else 0, 2)
        is_passed = score >= exam.passing_score
        
        # Сохранение в БД
        db_result = models.ExamResult(
            user_name=submission.user_name,  # Добавляем имя
            exam_id=exam_id,
            score=score,
            is_passed=is_passed,
            correct_answers=correct_count,
            total_questions=total,
            started_at=submission.started_at,  
            submitted_at=submission.submitted_at,
            incorrect_answers=incorrect_answers,  # Сохраняем неправильные ответы                          
        )
        
        db.add(db_result)
        db.commit()
        db.refresh(db_result)
        
        resdb = {
            "id": db_result.id,
            "user_name": db_result.user_name,
            "exam_id": db_result.exam_id,
            "score": db_result.score,
            "is_passed": db_result.is_passed,
            "correct_answers": db_result.correct_answers,
            "total_questions": db_result.total_questions,
            "started_at": db_result.started_at,
            "submitted_at": db_result.submitted_at,
            "details": result_details,
            "time_limit": exam.time_limit,
            "passing_score": exam.passing_score,
            "incorrect_answers": db_result.incorrect_answers,  # Добавляем неправильные ответы             
        }
        print(f"Результат пишим в базу: {resdb}")
        return resdb

    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Ошибка при сохранении результата: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
@app.get("/exam-results/{exam_id}/", response_model=List[schemas.ExamResultResponse])
def get_exam_results(exam_id: int, db: Session = Depends(get_db)):
    return db.query(models.ExamResult)\
        .filter(models.ExamResult.exam_id == exam_id)\
        .order_by(models.ExamResult.submitted_at.desc())\
        .all()
