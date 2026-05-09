from django.contrib import admin

from .models import Article, Infocard, MnemonicCard, Proverb

for m in (Infocard, MnemonicCard, Article, Proverb):
    admin.site.register(m)
