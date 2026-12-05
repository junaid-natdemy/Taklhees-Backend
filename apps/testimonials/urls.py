"""URL routing for apps.testimonials mounted under /api/v1/testimonials/."""

from django.urls import re_path
from .views import (
    AdminTestimonialDetailView,
    AdminTestimonialListCreateView,
    AdminTestimonialSummaryView,
    PublicTestimonialListView,
    PublicTestimonialSubmitView,
)

app_name = 'testimonials'

urlpatterns = [
    re_path(
        r'^admin/summary/?$',
        AdminTestimonialSummaryView.as_view(),
        name='admin-testimonial-summary',
    ),
    re_path(
        r'^admin/?$',
        AdminTestimonialListCreateView.as_view(),
        name='admin-testimonial-list',
    ),
    re_path(
        r'^admin/(?P<pk>\d+)/?$',
        AdminTestimonialDetailView.as_view(),
        name='admin-testimonial-detail',
    ),
    re_path(
        r'^submit/?$',
        PublicTestimonialSubmitView.as_view(),
        name='public-testimonial-submit',
    ),
    re_path(
        r'^$',
        PublicTestimonialListView.as_view(),
        name='public-testimonial-list',
    ),
]
