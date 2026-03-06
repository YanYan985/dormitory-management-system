from django.urls import path

from . import views

app_name = "rooms"

urlpatterns = [
    path("", views.room_list, name="room_list"),
    path("<int:pk>/", views.room_detail, name="room_detail"),
    path("admin/", views.room_admin_list, name="room_admin_list"),
    path("admin/create/", views.room_create, name="room_create"),
    path("admin/<int:pk>/edit/", views.room_update, name="room_update"),
    path("admin/<int:pk>/delete/", views.room_delete, name="room_delete"),
]

