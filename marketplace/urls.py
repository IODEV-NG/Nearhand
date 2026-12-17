from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("services/new/", views.service_edit, name="service_new"),
    path("services/<int:pk>/", views.service_detail, name="service_detail"),
    path("services/<int:pk>/edit/", views.service_edit, name="service_edit"),
    path("services/<int:pk>/slots/", views.slots, name="slots"),
    path("saved/", TemplateView.as_view(template_name="marketplace/soon.html",
                                        extra_context={"title": "Saved", "icon": "heart"}), name="saved"),
    path("alerts/", TemplateView.as_view(template_name="marketplace/soon.html",
                                         extra_context={"title": "Alerts", "icon": "bell"}), name="alerts"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("bookings/<int:pk>/<str:action>/", views.booking_action, name="booking_action"),
]
