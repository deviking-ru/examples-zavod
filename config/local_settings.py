import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent



ALLOWED_HOSTS = [
    "exams.deviklab.ru",
    "deviklab.ru",
    "localhost",
    "127.0.0.1",
    "213.171.28.44",
]

CSRF_TRUSTED_ORIGINS = ['https://*.deviklab.ru']

STATICFILES_DIRS = (
    os.path.join(BASE_DIR, 'assets/'),
)

STATIC_URL = "/static/"
STATIC_ROOT = os.path.join(BASE_DIR, 'static')

MEDIA_ROOT = os.path.join(BASE_DIR, "media")
MEDIA_URL = "/media/"
