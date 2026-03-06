from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("", views.payment_list, name="payment_list"),
    path("vnpay/<int:pk>/", views.create_vnpay_payment, name="create_vnpay_payment"),
    path("vnpay_return/", views.vnpay_return, name="vnpay_return"),
    path("admin/<int:pk>/verify/", views.verify_payment, name="verify_payment"),
    path("admin/create/", views.payment_create, name="payment_create"),
]

