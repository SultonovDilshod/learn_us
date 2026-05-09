from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    EducationLevelViewSet,
    InterestViewSet,
    LanguageViewSet,
    TopicViewSet,
    WorkspaceTypeViewSet,
)

router = DefaultRouter()
router.register("languages", LanguageViewSet, basename="language")
router.register("workspaces", WorkspaceTypeViewSet, basename="workspace")
router.register("education-levels", EducationLevelViewSet, basename="education-level")
router.register("interests", InterestViewSet, basename="interest")
router.register("categories", CategoryViewSet, basename="category")
router.register("topics", TopicViewSet, basename="topic")

urlpatterns = router.urls
