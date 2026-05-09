from rest_framework.routers import DefaultRouter

from .views import (
    ArticleViewSet,
    InfocardViewSet,
    MnemonicCardViewSet,
    ProverbViewSet,
    PublicStatsView,
)

router = DefaultRouter()
router.register("infocards", InfocardViewSet, basename="infocard")
router.register("mnemonic-cards", MnemonicCardViewSet, basename="mnemonic-card")
router.register("articles", ArticleViewSet, basename="article")
router.register("proverbs", ProverbViewSet, basename="proverb")
router.register("stats", PublicStatsView, basename="stats")

urlpatterns = router.urls
