from rest_framework.routers import DefaultRouter

from .views import ChallengeViewSet, MyChallengesViewSet

router = DefaultRouter()
router.register("my", MyChallengesViewSet, basename="my-challenge")
router.register("", ChallengeViewSet, basename="challenge")

urlpatterns = router.urls
