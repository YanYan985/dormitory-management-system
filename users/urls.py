from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("profile/", views.profile_view, name="profile"),
    path("reports/", views.reports_view, name="reports"),
    path("reports/export-excel/", views.export_excel_report, name="export_excel_report"),
    path("settings/", views.settings_view, name="settings"),
    path("notifications/", views.notifications_view, name="notifications"),
    path("admin/users/", views.admin_user_list, name="admin_user_list"),
    path("dev/reset-password/", views.dev_reset_password, name="dev_reset_password"),
]

