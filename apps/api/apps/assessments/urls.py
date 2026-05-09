from rest_framework.routers import DefaultRouter

from .views import TestAttemptViewSet, TestViewSet

router = DefaultRouter()
router.register("attempts", TestAttemptViewSet, basename="test-attempt")
router.register("", TestViewSet, basename="test")

urlpatterns = router.urls
