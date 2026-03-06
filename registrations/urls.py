from django.urls import path

from . import views

app_name = "registrations"

urlpatterns = [
    path("", views.registration_list, name="registration_list"),
    path("apply/", views.registration_list, name="registration_apply"),
    path("approve/<int:pk>/", views.approve_registration, name="approve_registration"),
    path("reject/<int:pk>/", views.reject_registration, name="reject_registration"),
]

