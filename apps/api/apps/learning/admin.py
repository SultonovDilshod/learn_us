from django.contrib import admin

from .models import LearnedCard, Level, ReviewSchedule, XPEvent

for m in (LearnedCard, ReviewSchedule, XPEvent, Level):
    admin.site.register(m)
