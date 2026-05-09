"""Create a small set of demo content for local development."""
from django.core.management.base import BaseCommand

from apps.assessments.models import QuestionKind, Test, TestChoice, TestQuestion
from apps.challenges.models import Challenge, ChallengeDay, ChallengeKind
from apps.content.models import Article, Infocard, MnemonicCard, Proverb
from apps.taxonomy.models import Category, Interest, WorkspaceType


class Command(BaseCommand):
    help = "Seed a few demo infocards, mnemonics, articles, proverbs, tests, challenges."

    def handle(self, *args, **options):
        if Infocard.objects.exists():
            self.stdout.write("Demo content already present, skipping.")
            return

        general = Category.objects.get(slug="general")
        geo = Category.objects.get(slug="geography")
        applicant = WorkspaceType.objects.get(slug="applicant")
        general_i = Interest.objects.get(slug="general-knowledge")

        infocard = Infocard.objects.create(
            title_i18n={"uz": "O‘zbekiston poytaxti", "ru": "Столица Узбекистана", "en": "Capital of Uzbekistan"},
            short_text_i18n={
                "uz": "O‘zbekiston Respublikasining poytaxti — Toshkent shahri.",
                "ru": "Столица Республики Узбекистан — город Ташкент.",
                "en": "The capital of Uzbekistan is Tashkent.",
            },
            body_i18n={
                "uz": "Toshkent — Markaziy Osiyoning eng yirik shaharlaridan biri.",
                "ru": "Ташкент — один из крупнейших городов Центральной Азии.",
                "en": "Tashkent is one of the largest cities in Central Asia.",
            },
            category=geo,
            level=1,
            keywords=["uzbekistan", "tashkent", "capital"],
            published=True,
        )
        infocard.target_workspaces.add(applicant)
        infocard.target_interests.add(general_i)

        MnemonicCard.objects.create(
            infocard=infocard,
            question_i18n={"uz": "O‘zbekiston poytaxti qaysi shahar?", "ru": "Какой город — столица Узбекистана?", "en": "What is the capital of Uzbekistan?"},
            answer_i18n={"uz": "Toshkent", "ru": "Ташкент", "en": "Tashkent"},
            mnemonic_i18n={"uz": "Toshkent — toshdek mustahkam poytaxt.", "ru": "Ташкент — крепкая, как камень, столица.", "en": "Tashkent — capital as solid as stone."},
            category=geo,
            level=1,
        )

        Article.objects.create(
            title_i18n={"uz": "Mustaqil ta'lim haqida", "ru": "О самостоятельном обучении", "en": "About self-education"},
            summary_i18n={"uz": "Qisqa kirish.", "ru": "Краткое введение.", "en": "Brief intro."},
            body_i18n={
                "uz": "Muntazam takrorlash xotirani mustahkamlaydi.",
                "ru": "Регулярное повторение укрепляет память.",
                "en": "Regular repetition strengthens memory.",
            },
            read_minutes=3,
            published=True,
        )

        Proverb.objects.create(
            text_i18n={"uz": "Bilim — kuch.", "ru": "Знание — сила.", "en": "Knowledge is power."},
            meaning_i18n={"uz": "Bilim insonga kuch beradi.", "ru": "Знание дает человеку силу.", "en": "Knowledge gives a person strength."},
        )

        test = Test.objects.create(
            title_i18n={"uz": "Geografiya: kirish testi", "ru": "География: вводный тест", "en": "Geography: intro test"},
            description_i18n={"uz": "5 ta savol.", "ru": "5 вопросов.", "en": "5 questions."},
            kind="simple",
            level=1,
            category=geo,
            published=True,
        )
        q = TestQuestion.objects.create(
            test=test,
            kind=QuestionKind.SINGLE,
            prompt_i18n={"uz": "O‘zbekiston poytaxti?", "ru": "Столица Узбекистана?", "en": "Capital of Uzbekistan?"},
            points=1,
            order=1,
        )
        TestChoice.objects.create(question=q, text_i18n={"uz": "Toshkent", "ru": "Ташкент", "en": "Tashkent"}, is_correct=True, order=1)
        TestChoice.objects.create(question=q, text_i18n={"uz": "Samarqand", "ru": "Самарканд", "en": "Samarkand"}, is_correct=False, order=2)
        TestChoice.objects.create(question=q, text_i18n={"uz": "Buxoro", "ru": "Бухара", "en": "Bukhara"}, is_correct=False, order=3)

        ch = Challenge.objects.create(
            title_i18n={"uz": "10 kunlik umumiy bilim", "ru": "10-дневный общий курс", "en": "10-day general challenge"},
            description_i18n={"uz": "Har kuni qisqa o‘qish.", "ru": "Короткое чтение каждый день.", "en": "Short daily reading."},
            kind=ChallengeKind.TEN,
            length_days=10,
            published=True,
        )
        for i in range(1, 11):
            ChallengeDay.objects.create(challenge=ch, day_index=i, title_i18n={"uz": f"Kun {i}", "ru": f"День {i}", "en": f"Day {i}"})

        self.stdout.write(self.style.SUCCESS("Demo content seeded."))
        _ = general  # silence unused warning
