# settings.py
import environ
import os
from pathlib import Path
from django.urls import reverse_lazy
import datetime

# --- django-environ setup ---
# Определяем базовую директорию проекта
BASE_DIR = Path(__file__).resolve().parent.parent

# Инициализируем environ
env = environ.Env(
    # Устанавливаем типы данных и значения по умолчанию
    DEBUG=(bool, False),
    DATABASE_PORT=(int, 5432),
    DJANGO_PORT=(int, 8000),
    FASTAPI_PORT=(int, 8001),
    EXAMS_PORT=(int, 7770),
    TSD_PORT=(int, 3330),
    NGINX_PORT=(int, 80),
    NGINX_SSL_PORT=(int, 443),
    # SECRET_KEY не имеет дефолтного значения здесь, он обязателен
)

# Читаем .env файл
environ.Env.read_env(os.path.join(BASE_DIR, '.env'))

# Теперь можно использовать env('VAR_NAME') для получения переменных

# --- Основные настройки ---
# SECURITY WARNING: keep the secret key used in production secret!
# SECRET_KEY обязателен, если он отсутствует, будет вызвано исключение
SECRET_KEY = env('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env('DEBUG')

# ALLOWED_HOSTS можно также вынести в .env, например:
# ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com
# Тогда: ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1'])
# Пока оставим как в вашем local_settings/prod_settings
# ALLOWED_HOSTS = [] # Будет загружен из local_settings.py или prod_settings.py

print("привет")
if DEBUG:
    print("DEBUG==True")
else:
    print("DEBUG==False")

# Загрузка дополнительных настроек из local или prod
# (Эта часть остается, предполагая, что local_settings.py/prod_settings.py
# содержат специфичные для окружения настройки типа ALLOWED_HOSTS,
# которые не вынесены в .env)
if DEBUG:
    try:
        from .local_settings import * # NOQA
        print("local_settings loaded")
    except ImportError:
        print("local_settings.py not found")
else:
    try:
        from .prod_settings import * # NOQA
        print("prod_settings loaded")
    except ImportError:
        print("prod_settings.py not found")


# Application definition
INSTALLED_APPS = [
    'jazzmin',
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "ckeditor",
    "ckeditor_uploader",
    # debug_toolbar может быть опциональным в зависимости от DEBUG
    # но мы оставим как есть
    # "debug_toolbar",
    "django_bootstrap5",
    "crispy_forms",
    "crispy_bootstrap5",
    "services",
    "social_django",
    "import_export",
    "slick_reporting",

    "users",
    "exams",
]

MIDDLEWARE = [
    # debug_toolbar тоже может быть опциональным
    # "debug_toolbar.middleware.DebugToolbarMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"], # Используем Path
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases
# Используем env.db() для парсинга DATABASE_URL или задаем вручную
# В вашем .env DATABASE_URL не указан, поэтому настраиваем вручную
DATABASES = {
    'default': {
        # Эти значения будут взяты из .env
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('DATABASE_NAME'),
        'USER': env('DATABASE_USER'),
        'PASSWORD': env('DATABASE_PASSWORD'),
        'HOST': env('DATABASE_HOST'),
        'PORT': env('POSTGRES_PORT'),
    }
}

# Password validation
# https://docs.djangoproject.com/en/4.2/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization
# https://docs.djangoproject.com/en/4.2/topics/i18n/
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

# Default primary key field type
# https://docs.djangoproject.com/en/4.2/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Настройки приложений ---
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

INTERNAL_IPS = [
    "127.0.0.1",
]

SOCIAL_AUTH_JSONFIELD_ENABLED = True

AUTH_USER_MODEL = 'users.User' # Предполагая, что это ваша модель пользователя

SECURE_CROSS_ORIGIN_OPENER_POLICY = None

# Default profile url
LOGIN_REDIRECT_URL = reverse_lazy('users:login')

# Supported Auth Backends
AUTHENTICATION_BACKENDS = (
    'social_core.backends.telegram.TelegramAuth',
    'django.contrib.auth.backends.ModelBackend',
)

# --- Джазмин Админка ---
JAZZMIN_UI_TWEAKS = {
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,
    "brand_colour": False,
    "accent": "accent-primary",
    "navbar": "navbar-dark",
    "no_navbar_border": False,
    "navbar_fixed": False,
    "layout_boxed": False,
    "footer_fixed": False,
    "sidebar_fixed": False,
    "sidebar": "sidebar-dark-primary",
    "sidebar_nav_small_text": False,
    "sidebar_disable_expand": False,
    "sidebar_nav_child_indent": False,
    "sidebar_nav_compact_style": False,
    "sidebar_nav_legacy_style": False,
    "sidebar_nav_flat_style": False,
    "theme": "flatly",
    "dark_mode_theme": "slate",
    "button_classes": {
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success"
    },
    "sticky_actions": True,
    "actions_sticky_top": True
}
JAZZMIN_SETTINGS = {
    "site_title": "Grand Line - Завод",
    "site_brand": "Grand Line - Завод",
    "show_ui_builder": False,
}

CKEDITOR_UPLOAD_PATH = "uploads/"

SLICK_REPORTING_SETTINGS = {
    "DEFAULT_START_DATE_TIME": '1999-01-01 00:00:00',
    "DEFAULT_END_DATE_TIME": datetime.datetime.today(),
}

# --- Безопасность ---
# CSRF_TRUSTED_ORIGINS можно также вынести в .env
# CSRF_TRUSTED_ORIGINS=https://*.deviklab.ru,https://*.yourdomain.com
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=['https://*.deviklab.ru'])

# --- Логирование ---
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,

    'formatters': {
        "main_format": {
            "format": "{asctime} - {levelname} - {module} - {filename} - {message}",
            "style": "{",
        },
    },

    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'main_format',
        },
        'file': {
            'class': 'logging.FileHandler',
            'formatter': 'main_format',
            'filename': BASE_DIR / 'log.log' # Используем Path
        },
    },

    'loggers': {
        'main': {
            'handlers': ['console', 'file'],
            # Уровень логирования теперь корректно зависит от DEBUG
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': True,
        },
        # Добавим логгер для ошибок запросов Django
        'django.request': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG' if DEBUG else 'ERROR',
            'propagate': False, # Не распространять, чтобы избежать дублирования
        },
    },
}

# --- Дополнительные переменные из .env (для использования в приложении) ---
# Эти переменные не являются стандартными настройками Django,
# но могут быть полезны в вашем коде
# FLET_HOST = env('FLET_HOST')
# EXAMS_PORT = env('EXAMS_PORT')
# TSD_PORT = env('TSD_PORT')
# FASTAPI_HOST = env('FASTAPI_HOST')
# FASTAPI_PORT = env('FASTAPI_PORT')
# API_ENDPOINTS_URL = env('API_ENDPOINTS_URL')
# NGINX_PORT = env('NGINX_PORT')
# NGINX_SSL_PORT = env('NGINX_SSL_PORT')
# DOMAIN = env('DOMAIN')
# DJANGO_HOST = env('DJANGO_HOST')
# DJANGO_PORT = env('DJANGO_PORT')
# DJANGO_SETTINGS_MODULE_ENV = env('DJANGO_SETTINGS_MODULE') # Имя модуля из .env
# API_DATABASE_CONNECT = env('API_DATABASE_CONNECT') # Можно использовать env.db() если это URL
