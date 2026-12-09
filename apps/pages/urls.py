"""URL routing for apps.pages mounted under /api/v1/pages/."""

from django.urls import re_path
from .views import (
    AdminDriftWallDetailView,
    AdminDriftWallListView,
    AdminPageDetailView,
    AdminPageListView,
    AdminSectionResetView,
    AdminSectionUpdateView,
    PublicDriftWallListView,
    PublicPageDetailView,
)

app_name = 'pages'

urlpatterns = [
    re_path(r'^driftwall/?$', PublicDriftWallListView.as_view(), name='public-driftwall-list'),
    re_path(r'^admin/driftwall/?$', AdminDriftWallListView.as_view(), name='admin-driftwall-list'),
    re_path(
        r'^admin/driftwall/(?P<pk>[0-9]+)/?$',
        AdminDriftWallDetailView.as_view(),
        name='admin-driftwall-detail',
    ),
    re_path(r'^admin/?$', AdminPageListView.as_view(), name='admin-page-list'),
    re_path(
        r'^admin/(?P<page_slug>[-a-zA-Z0-9_]+)/sections/(?P<section_key>[-a-zA-Z0-9_]+)/reset/?$',
        AdminSectionResetView.as_view(),
        name='admin-section-reset',
    ),
    re_path(
        r'^admin/(?P<page_slug>[-a-zA-Z0-9_]+)/sections/(?P<section_key>[-a-zA-Z0-9_]+)/?$',
        AdminSectionUpdateView.as_view(),
        name='admin-section-update',
    ),
    re_path(
        r'^admin/(?P<page_slug>[-a-zA-Z0-9_]+)/?$',
        AdminPageDetailView.as_view(),
        name='admin-page-detail',
    ),
    re_path(
        r'^public/(?P<page_slug>[-a-zA-Z0-9_]+)/?$',
        PublicPageDetailView.as_view(),
        name='public-page-detail',
    ),
]
