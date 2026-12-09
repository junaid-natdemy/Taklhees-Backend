"""URL routing for apps.services mounted under /api/v1/services/."""

from django.urls import re_path
from .views import (
    AdminServiceCategoryDetailView,
    AdminServiceCategoryListCreateView,
    AdminServiceItemDetailView,
    AdminServiceItemListCreateView,
    AdminServiceSwapFeaturedView,
    PublicFeaturedServiceListView,
    PublicServiceCategoryDetailView,
    PublicServiceCategoryListView,
)

app_name = 'services'

urlpatterns = [
    re_path(
        r'^featured/?$',
        PublicFeaturedServiceListView.as_view(),
        name='public-featured-list',
    ),
    re_path(
        r'^categories/?$',
        PublicServiceCategoryListView.as_view(),
        name='public-category-list',
    ),
    re_path(
        r'^categories/(?P<slug>[-a-zA-Z0-9_]+)/?$',
        PublicServiceCategoryDetailView.as_view(),
        name='public-category-detail',
    ),
    re_path(
        r'^admin/categories/?$',
        AdminServiceCategoryListCreateView.as_view(),
        name='admin-category-list-create',
    ),
    re_path(
        r'^admin/categories/(?P<pk>\d+)/?$',
        AdminServiceCategoryDetailView.as_view(),
        name='admin-category-detail',
    ),
    re_path(
        r'^admin/items/?$',
        AdminServiceItemListCreateView.as_view(),
        name='admin-item-list-create',
    ),
    re_path(
        r'^admin/items/swap-featured/?$',
        AdminServiceSwapFeaturedView.as_view(),
        name='admin-item-swap-featured',
    ),
    re_path(
        r'^admin/items/(?P<pk>\d+)/?$',
        AdminServiceItemDetailView.as_view(),
        name='admin-item-detail',
    ),
]
