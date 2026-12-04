
"""
URL configuration for messmaster project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    # Language switching
    path("i18n/", include("django.conf.urls.i18n")),
]

urlpatterns += i18n_patterns(
    # Django Admin
    path("admin/", admin.site.urls),

    # MessMaster application
    path("", include("core.urls")),
)
