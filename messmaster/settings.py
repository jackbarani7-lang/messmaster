
"""
Django settings for MessMaster project.
Production-ready configuration for Render deployment.
"""

import os
from pathlib import Path
import dj_database_url


# BASE DIRECTORY
BASE_DIR = Path(__file__).resolve().parent.parent


# SECURITY SETTINGS
SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "dev-only-key-change-this-before-production"
)

DEBUG = os.environ.get("DEBUG", "True").lower() == "true"


# ALLOWED HOSTS
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

RENDER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME")

if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)


# INSTALLED APPS
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "core",
]


# MIDDLEWARE
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",

    "whitenoise.middleware.WhiteNoiseMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",

    "django.middleware.locale.LocaleMiddleware",

    "django.middleware.common.CommonMiddleware",

    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# URL CONFIGURATION
ROOT_URLCONF = "messmaster.urls"


# TEMPLATES
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [BASE_DIR / "templates"],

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


# WSGI / ASGI
WSGI_APPLICATION = "messmaster.wsgi.application"

ASGI_APPLICATION = "messmaster.asgi.application"


# DATABASE CONFIGURATION
# SQLite for local development.
# DATABASE_URL can be used for PostgreSQL on Render.

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}


# PASSWORD VALIDATION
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


# LANGUAGE CONFIGURATION
LANGUAGE_CODE = "en"

LANGUAGES = [
    ("en", "English"),
    ("ta", "தமிழ்"),
    ("hi", "हिन्दி"),
    ("te", "తెలుగు"),
    ("ml", "മലയാളം"),
]

LOCALE_PATHS = [
    BASE_DIR / "locale",
]


# TIME ZONE
TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = True


# STATIC FILES
STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}


# MEDIA FILES
MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# DEFAULT PRIMARY KEY
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# LOGIN / LOGOUT
LOGIN_URL = "login"

LOGIN_REDIRECT_URL = "dashboard"

LOGOUT_REDIRECT_URL = "login"


# RENDER SECURITY
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

MEAL_FINE_AMOUNT = 50

LANGUAGES = [
    ("en", "English"),
    ("ta", "தமிழ்"),
    ("hi", "हिन्दी"),
]

if not DEBUG:

    if not os.environ.get("SECRET_KEY"):
        raise RuntimeError(
            "Production SECRET_KEY is required."
        )

    SECURE_SSL_REDIRECT = True

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_CONTENT_TYPE_NOSNIFF = True

    if RENDER_HOST:
        CSRF_TRUSTED_ORIGINS = [
            f"https://{RENDER_HOST}"
        ]