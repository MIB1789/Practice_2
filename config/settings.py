"""Настройки подключения к учебной базе Neon."""

import os
import re
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

student_login = os.environ.get("NEON_USER", "")
password = os.environ.get("NEON_PASSWORD", "")
if not re.fullmatch(r"student_(?:0[1-9]|[1-6][0-9]|70)", student_login) or not password:
    raise ImproperlyConfigured(
        "В файле .env укажите выданные преподавателем NEON_USER и NEON_PASSWORD."
    )

SECRET_KEY = "local-library-practice"
INSTALLED_APPS = ["library"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ.get(
            "NEON_HOST", "ep-gentle-bird-be86a441.c-9.us-east-2.aws.neon.tech"
        ),
        "PORT": os.environ.get("NEON_PORT", "5432"),
        "NAME": os.environ.get("NEON_DB", "sql_practice"),
        "USER": student_login,
        "PASSWORD": password,
        "OPTIONS": {
            "sslmode": os.environ.get("NEON_SSLMODE", "require"),
            "connect_timeout": 10,
        },
    }
}
