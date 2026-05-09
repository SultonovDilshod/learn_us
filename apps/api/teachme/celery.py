"""Celery app for background tasks (notifications, dispatch)."""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "teachme.settings.dev")

app = Celery("teachme")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
