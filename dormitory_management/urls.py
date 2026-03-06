"""
URL configuration for dormitory_management project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('users.urls', namespace='users')),
    path('students/', include('students.urls', namespace='students')),
    path('rooms/', include('rooms.urls', namespace='rooms')),
    path('registrations/', include('registrations.urls', namespace='registrations')),
    path('payments/', include('payments.urls', namespace='payments')),
    # built-in auth views: password reset, etc.
    path('accounts/', include('django.contrib.auth.urls')),
]

from django.conf.urls import handler404, handler403
handler404 = 'users.views.error_404_view'
handler403 = 'users.views.error_403_view'

from django.views.static import serve
from django.urls import re_path

urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.STATIC_ROOT}),
]
