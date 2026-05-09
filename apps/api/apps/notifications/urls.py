from rest_framework.routers import DefaultRouter

from .views import MyNotificationsViewSet, NotificationAdminViewSet

router = DefaultRouter()
router.register("admin", NotificationAdminViewSet, basename="notification-admin")
router.register("my", MyNotificationsViewSet, basename="my-notification")

urlpatterns = router.urls
