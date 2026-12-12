import logging
import flet as ft
from dotenv import load_dotenv
from typing import Dict

from pydantic_settings import BaseSettings, SettingsConfigDict


file_log = logging.FileHandler('exams.log')
console_out = logging.StreamHandler()

logging.basicConfig(
    handlers=(file_log, console_out),
    format="%(filename)s:%(lineno)d #%(levelname)-8s [%(asctime)s] - %(name)s - %(message)s",
    datefmt='%m.%d.%Y %H:%M:%S',
    level=logging.INFO,
)

logger = logging.getLogger(__name__)

load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
    )

    SECRET_KEY: str
    DATABASE_USER: str
    DATABASE_PASSWORD: str
    API_ENDPOINTS_URL: str
    API_DATABASE_CONNECT: str
    FLET_ROUTE_URL_STRATEGY: str = "path"

settings = Settings()


def show_snackbar(page: ft.Page, message: str)-> None:
    snack_bar = ft.SnackBar(content=ft.Text(message))
    page.overlay.append(snack_bar)
    snack_bar.open = True
    page.update()

class ExamSession:
    def __init__(self):
        self.answers: Dict[int, int] = {}  # {question_id: answer_id}
        self.correct_answers: Dict[int, int] = {}
        self.total_questions = 0