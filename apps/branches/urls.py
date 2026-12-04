"""URL routing for apps.branches mounted under /api/v1/branches/."""

from django.urls import re_path
from .views import (
    AdminBranchDetailView,
    AdminBranchListCreateView,
    PublicBranchDetailView,
    PublicBranchListView,
)

app_name = 'branches'

urlpatterns = [
    re_path(r'^admin/?$', AdminBranchListCreateView.as_view(), name='admin-list-create'),
    re_path(r'^admin/(?P<pk>\d+)/?$', AdminBranchDetailView.as_view(), name='admin-detail'),
    re_path(r'^$', PublicBranchListView.as_view(), name='public-list'),
    re_path(r'^(?P<slug>[-a-zA-Z0-9_]+)/?$', PublicBranchDetailView.as_view(), name='public-detail'),
]
