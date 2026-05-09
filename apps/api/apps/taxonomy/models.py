"""Reference taxonomies — workspace types, education levels, interests, …"""
from django.conf import settings
from django.db import models


class Language(models.Model):
    code = models.CharField(max_length=8, unique=True)
    name = models.CharField(max_length=64)

    class Meta:
        ordering = ("code",)

    def __str__(self) -> str:  # pragma: no cover
        return self.code


class _NamedI18N(models.Model):
    slug = models.SlugField(max_length=64, unique=True)
    name_i18n = models.JSONField(default=dict)  # {uz, ru, en}
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ("slug",)

    def __str__(self) -> str:  # pragma: no cover
        return self.name_i18n.get("uz") or self.slug


class WorkspaceType(_NamedI18N):
    """Bojxona, IIV, Milliy gvardiya, Prokuratura, Abituriyent, …"""

    is_custom = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="+",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )


class EducationLevel(_NamedI18N):
    """Oliy, O‘rta maxsus, O‘rta, Bakalavr, Magistr, PhD, Boshqa."""


class Interest(_NamedI18N):
    """Tarix, Geografiya, Matematika, Huquq, …"""


class Category(_NamedI18N):
    """Top-level content categories (Tabiat, Matematika, Din, Harbiy, …)."""


class Topic(_NamedI18N):
    """Sub-category under a Category."""

    category = models.ForeignKey(
        Category, related_name="topics", on_delete=models.CASCADE
    )
