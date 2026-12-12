# core/config.py
import logging
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Optional, List

# Настройки логирования
file_log = logging.FileHandler('logs.log')
console_out = logging.StreamHandler()

logging.basicConfig(
    handlers=(file_log, console_out),
    format="%(filename)s:%(lineno)d #%(levelname)-8s [%(asctime)s] - %(name)s - %(message)s",
    datefmt='%m.%d.%Y %H:%M:%S',
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения из .env файла
load_dotenv()

# Модель настроек с использованием Pydantic
class Settings(BaseModel):
    DB_PATH: Optional[str] = Field(default_factory=lambda: "detal_database.db")

# Экземпляр настроек
settings = Settings()