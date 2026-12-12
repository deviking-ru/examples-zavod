from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from sqlalchemy import inspect
from exams.exams_app.core import settings


engine = create_engine(settings.API_DATABASE_CONNECT)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# После создания engine
inspector = inspect(engine)
print("Available tables:", inspector.get_table_names())

# Проверка существования нужных таблиц
required_tables = {'exams_exam', 'exams_question', 'exams_answer','exams_examresult'}
existing_tables = set(inspector.get_table_names())

if not required_tables.issubset(existing_tables):
    print(f"Missing tables: {required_tables - existing_tables}")
    Base.metadata.create_all(bind=engine)
    print("Tables created")
    

def check_connection():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 'Database is alive'"))
            print("Connection check:", result.scalar())
    except Exception as e:
        print("Connection error:", e)

def check_database():
    with engine.connect() as conn:
        # Проверка версии PostgreSQL
        postgres_version = conn.execute(text("SELECT version()")).scalar()
        print("PostgreSQL version:", postgres_version)
        
        # Проверка существования таблицы exams
        if inspector.has_table("exams_exam"):
            exam_count = conn.execute(text("SELECT COUNT(*) FROM exams_exam")).scalar()
            print(f"Found {exam_count} exams in database")
            
# Вызовите проверку подключения при старте
check_connection()
check_database()