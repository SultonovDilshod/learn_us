from rest_framework.routers import DefaultRouter

from .views import LearnedCardViewSet, LevelViewSet, ReviewViewSet, XPViewSet

router = DefaultRouter()
router.register("learned-cards", LearnedCardViewSet, basename="learned-card")
router.register("review", ReviewViewSet, basename="review")
router.register("xp", XPViewSet, basename="xp")
router.register("levels", LevelViewSet, basename="level")

urlpatterns = router.urls
