from django.urls import path

from .views import AdminDashboardView, PublicLandingView

urlpatterns = [
    path("admin/dashboard", AdminDashboardView.as_view()),
    path("landing", PublicLandingView.as_view()),
]
