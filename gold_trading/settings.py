from pathlib import Path
import os

GOLD_API_KEY = os.environ.get("GOLD_API_KEY")


BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "replace-this-secret-key"
DEBUG = True

# settings.py
GOLD_API_PROVIDER = "metalsapi"  # or "metalpriceapi"
GOLD_API_KEY = "your_api_key_here"  # store real key in env for production
GOLD_API_BASE_CURRENCY = "INR"  # currency you want rates in, e.g. INR or USD


ALLOWED_HOSTS = []

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "trader",  # ← Your app
]

AUTH_USER_MODEL = "trader.User"  # ← Custom User

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "gold_trading.urls"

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

WSGI_APPLICATION = "gold_trading.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",  # change to postgres if needed
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/portfolio/"
LOGOUT_REDIRECT_URL = "/login/"


MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Razorpay Configuration
RAZORPAY_KEY_ID = "rzp_test_STMWlDyuqr4F50"
RAZORPAY_KEY_SECRET = "ne55i3q7LIoX2fsaocE7XJJr"

