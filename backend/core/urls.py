"""
core/urls.py

Main URL configuration for the AssetFlow project.
Each module's URLs are included with an 'api/' prefix for RESTful conventions.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication & Users API
    path('api/auth/', include('users.urls')),

    # Dashboard API
    path('api/dashboard/', include('dashboard.urls')),
]
