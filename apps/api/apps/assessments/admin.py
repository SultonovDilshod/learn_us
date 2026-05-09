from django.contrib import admin

from .models import Test, TestAttempt, TestChoice, TestQuestion

for m in (Test, TestQuestion, TestChoice, TestAttempt):
    admin.site.register(m)
