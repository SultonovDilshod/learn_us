from django.contrib import admin

from .models import Category, EducationLevel, Interest, Language, Topic, WorkspaceType

for model in (Language, WorkspaceType, EducationLevel, Interest, Category, Topic):
    admin.site.register(model)
