"""URL routing for public and admin Takhlees Gallery APIs."""

from django.urls import path
from .views import (
    AdminGalleryCategoryDetailView,
    AdminGalleryCategoryListCreateView,
    AdminGalleryItemDetailView,
    AdminGalleryItemListCreateView,
    AdminGallerySwapFeaturedView,
    PublicGalleryListView,
)

urlpatterns = [
    path('', PublicGalleryListView.as_view(), name='gallery-public-list'),
    path(
        'admin/category-list',
        AdminGalleryCategoryListCreateView.as_view(),
        name='gallery-admin-category-list-clean',
    ),
    path(
        'admin/categories',
        AdminGalleryCategoryListCreateView.as_view(),
        name='gallery-admin-category-list-noslash',
    ),
    path(
        'admin/categories/',
        AdminGalleryCategoryListCreateView.as_view(),
        name='gallery-admin-category-list',
    ),
    path(
        'admin/categories/<int:pk>',
        AdminGalleryCategoryDetailView.as_view(),
        name='gallery-admin-category-detail-noslash',
    ),
    path(
        'admin/categories/<int:pk>/',
        AdminGalleryCategoryDetailView.as_view(),
        name='gallery-admin-category-detail',
    ),
    path(
        'admin/photos',
        AdminGalleryItemListCreateView.as_view(),
        name='gallery-admin-item-list-clean',
    ),
    path(
        'admin/items',
        AdminGalleryItemListCreateView.as_view(),
        name='gallery-admin-item-list-noslash',
    ),
    path(
        'admin/items/',
        AdminGalleryItemListCreateView.as_view(),
        name='gallery-admin-item-list',
    ),
    path(
        'admin/photos/swap-featured',
        AdminGallerySwapFeaturedView.as_view(),
        name='gallery-admin-swap-featured',
    ),
    path(
        'admin/items/<int:pk>',
        AdminGalleryItemDetailView.as_view(),
        name='gallery-admin-item-detail-noslash',
    ),
    path(
        'admin/items/<int:pk>/',
        AdminGalleryItemDetailView.as_view(),
        name='gallery-admin-item-detail',
    ),
]
