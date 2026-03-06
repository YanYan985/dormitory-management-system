from django.urls import path

from . import views

app_name = "students"

urlpatterns = [
    path("", views.student_list, name="student_list"),
    path("admin/create/", views.student_create, name="student_create"),
    path("admin/<int:pk>/edit/", views.student_update, name="student_update"),
]

