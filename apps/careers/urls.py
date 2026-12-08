"""URL routing for apps.careers mounted under /api/v1/careers/."""

from django.urls import re_path

from .views import (
    AdminJobApplicationDetailView,
    AdminJobApplicationListView,
    AdminJobOpeningDetailView,
    AdminJobOpeningListCreateView,
    PublicJobApplicationCreateView,
    PublicJobOpeningDetailView,
    PublicJobOpeningListView,
)

app_name = 'careers'

urlpatterns = [
    re_path(
        r'^admin/jobs/?$',
        AdminJobOpeningListCreateView.as_view(),
        name='admin-job-list',
    ),
    re_path(
        r'^admin/jobs/(?P<pk>\d+)/?$',
        AdminJobOpeningDetailView.as_view(),
        name='admin-job-detail',
    ),
    re_path(
        r'^admin/applications/?$',
        AdminJobApplicationListView.as_view(),
        name='admin-application-list',
    ),
    re_path(
        r'^admin/applications/(?P<pk>\d+)/?$',
        AdminJobApplicationDetailView.as_view(),
        name='admin-application-detail',
    ),
    re_path(
        r'^applications/?$',
        PublicJobApplicationCreateView.as_view(),
        name='public-application-create',
    ),
    re_path(
        r'^jobs/?$',
        PublicJobOpeningListView.as_view(),
        name='public-job-list',
    ),
    re_path(
        r'^jobs/(?P<slug>[-a-zA-Z0-9_]+)/?$',
        PublicJobOpeningDetailView.as_view(),
        name='public-job-detail',
    ),
]
