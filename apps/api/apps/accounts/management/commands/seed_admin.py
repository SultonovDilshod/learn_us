"""Create or update the default super-admin from .env values."""
from django.conf import settings
from django.core.management.base import BaseCommand

from apps.accounts.models import Profile, Role, User


class Command(BaseCommand):
    help = "Seed the default super-admin (Argon2 hashed) from ADMIN_EMAIL/ADMIN_PASSWORD."

    def handle(self, *args, **options):
        email = settings.ADMIN_EMAIL.strip().lower()
        password = settings.ADMIN_PASSWORD
        if not email or not password:
            self.stderr.write("ADMIN_EMAIL/ADMIN_PASSWORD .env'da bo'sh.")
            return

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "role": Role.SUPER_ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "must_change_password": True,
            },
        )
        user.set_password(password)
        user.role = Role.SUPER_ADMIN
        user.is_staff = True
        user.is_superuser = True
        if created:
            user.must_change_password = True
        user.save()

        Profile.objects.get_or_create(
            user=user,
            defaults={"first_name": "Super", "last_name": "Admin"},
        )

        action = "yaratildi" if created else "yangilandi"
        self.stdout.write(self.style.SUCCESS(
            f"Super-admin {action}: {email} (must_change_password=True, hash=Argon2)"
        ))
