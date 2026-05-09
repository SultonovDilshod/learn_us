from django.contrib import admin

from .models import Challenge, ChallengeDay, UserChallenge

for m in (Challenge, ChallengeDay, UserChallenge):
    admin.site.register(m)
