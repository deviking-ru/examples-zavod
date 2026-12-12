# api_server.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import json
import logging
from typing import Optional
import traceback

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Импортируем путь к базе данных из core.config
from core.config import settings

app = FastAPI(title="Kulman API")

# Настройка CORS (можно уточнить origins, если Flet будет на другом домене)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Временно разрешаем все, уточни по необходимости
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    logger.info("Корневая точка API")
    return {"message": "Kulman API is running"}

@app.get("/api/detal/{uuid}")
def get_detal(uuid: str):
    """Загружает деталь из базы данных по её UUID и возвращает JSON."""
    logger.info(f"Получен запрос к API для UUID: {uuid}")
    conn = None
    try:
        # Используем DB_PATH из settings
        logger.info(f"Подключение к базе данных: {settings.DB_PATH}")
        conn = sqlite3.connect(settings.DB_PATH)
        cursor = conn.cursor()
        # Ищем запись по UUID (в ОТДЕЛЬНОЙ колонке)
        logger.info(f"Выполняется запрос: SELECT data FROM detals WHERE uuid = ? с uuid: {uuid}")
        cursor.execute("SELECT data FROM detals WHERE uuid = ?", (uuid,))
        row = cursor.fetchone()
        if row:
            logger.info(f"Запись найдена для UUID: {uuid}")
            json_str = row[0]
            logger.info(f"Разбор JSON данных для UUID: {uuid}")
            detal_dict = json.loads(json_str)
            logger.info(f"Данные детали успешно загружены из БД для UUID: {uuid}, ключи: {list(detal_dict.keys()) if isinstance(detal_dict, dict) else 'Не словарь'}")
            # FastAPI автоматически сериализует dict в JSON
            return detal_dict
        else:
            logger.warning(f"Деталь с UUID: {uuid} не найдена в базе данных")
            raise HTTPException(status_code=404, detail="Деталь не найдена")
    except sqlite3.Error as error:
        error_msg = f"Ошибка БД при загрузке детали по UUID через API: {error}"
        logger.error(error_msg)
        logger.error(f"Трассировка: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Ошибка сервера")
    except json.JSONDecodeError as error:
        error_msg = f"Ошибка при разборе JSON для UUID {uuid} через API: {error}"
        logger.error(error_msg)
        logger.error(f"Трассировка: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Ошибка сервера")
    except Exception as error:
        error_msg = f"Неожиданная ошибка при загрузке детали по UUID через API: {error}"
        logger.error(error_msg)
        logger.error(f"Трассировка: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Ошибка сервера")
    finally:
        if conn:
            try:
                conn.close()
                logger.info(f"Соединение с базой данных закрыто для UUID: {uuid}")
            except Exception as close_error:
                logger.error(f"Ошибка при закрытии соединения с базой данных для UUID {uuid}: {close_error}")

if __name__ == "__main__":
    import uvicorn
    # Запуск на localhost:8555
    uvicorn.run(app, host="127.0.0.1", port=8555, log_level="info")
