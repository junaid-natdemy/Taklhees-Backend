"""URL routing for apps.accounts mounted under /api/v1/accounts/."""

from django.urls import re_path

from .views import (
    AdminLoginView,
    AdminLogoutView,
    AdminMeView,
    AdminTokenRefreshView,
)

app_name = 'accounts'

urlpatterns = [
    re_path(r'^login/?$', AdminLoginView.as_view(), name='login'),
    re_path(r'^logout/?$', AdminLogoutView.as_view(), name='logout'),
    re_path(r'^me/?$', AdminMeView.as_view(), name='me'),
    re_path(r'^refresh/?$', AdminTokenRefreshView.as_view(), name='refresh'),
]
