"""Production overrides — tuned for Railway."""
import os

from .base import *  # noqa: F401,F403
from .base import env

DEBUG = False

# Railway provides RAILWAY_PUBLIC_DOMAIN (e.g. teachme-api.up.railway.app)
# and RAILWAY_PRIVATE_DOMAIN. Append them to ALLOWED_HOSTS automatically.
_railway_public = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "").strip()
_railway_private = os.environ.get("RAILWAY_PRIVATE_DOMAIN", "").strip()
_extra_hosts = [h for h in (_railway_public, _railway_private) if h]

ALLOWED_HOSTS = list({*env.list("ALLOWED_HOSTS", default=[]), *_extra_hosts})
if not ALLOWED_HOSTS:
    # Last-resort fallback so the app boots; lock this down via env in prod.
    ALLOWED_HOSTS = ["*"]

# CSRF: include the api's own public URL plus any explicit overrides.
CSRF_TRUSTED_ORIGINS = list({
    *env.list("CSRF_TRUSTED_ORIGINS", default=[]),
    *(f"https://{h}" for h in _extra_hosts),
})

# CORS: explicitly allow the web frontend(s).
CORS_ALLOWED_ORIGINS = env.list("CORS_ORIGINS", default=[])
if not CORS_ALLOWED_ORIGINS:
    # Set CORS_ORIGINS=https://<web>.up.railway.app in Railway to lock this down.
    CORS_ALLOW_ALL_ORIGINS = True

# Email — fall back to console backend if SMTP isn't configured yet so
# deploys don't crash before email is set up.
if env("EMAIL_HOST", default=""):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Celery: MVP runs tasks eagerly. Add a worker service on Railway and set
# CELERY_TASK_ALWAYS_EAGER=False to enable async dispatch.
CELERY_TASK_ALWAYS_EAGER = env.bool("CELERY_TASK_ALWAYS_EAGER", default=True)

# Security headers — turn HSTS on only after the custom domain is fully HTTPS.
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=0)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = False
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = "DENY"
