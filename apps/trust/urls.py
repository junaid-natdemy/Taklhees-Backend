"""URL routing for Trust & Certificates APIs (supports both slash and no-slash for Next.js proxy)."""

from django.urls import path
from .views import (
    AdminTrustCategoryDetailView,
    AdminTrustCategoryListCreateView,
    AdminTrustDocumentDetailView,
    AdminTrustDocumentListCreateView,
    AdminTrustVisibilityView,
    PublicTrustListView,
)

urlpatterns = [
    path('', PublicTrustListView.as_view(), name='trust-public-list'),
    path(
        'admin/visibility',
        AdminTrustVisibilityView.as_view(),
        name='trust-admin-visibility-noslash',
    ),
    path(
        'admin/visibility/',
        AdminTrustVisibilityView.as_view(),
        name='trust-admin-visibility',
    ),
    path(
        'admin/categories',
        AdminTrustCategoryListCreateView.as_view(),
        name='trust-admin-category-list-noslash',
    ),
    path(
        'admin/categories/',
        AdminTrustCategoryListCreateView.as_view(),
        name='trust-admin-category-list',
    ),
    path(
        'admin/categories/<int:pk>',
        AdminTrustCategoryDetailView.as_view(),
        name='trust-admin-category-detail-noslash',
    ),
    path(
        'admin/categories/<int:pk>/',
        AdminTrustCategoryDetailView.as_view(),
        name='trust-admin-category-detail',
    ),
    path(
        'admin/documents',
        AdminTrustDocumentListCreateView.as_view(),
        name='trust-admin-document-list-noslash',
    ),
    path(
        'admin/documents/',
        AdminTrustDocumentListCreateView.as_view(),
        name='trust-admin-document-list',
    ),
    path(
        'admin/documents/<int:pk>',
        AdminTrustDocumentDetailView.as_view(),
        name='trust-admin-document-detail-noslash',
    ),
    path(
        'admin/documents/<int:pk>/',
        AdminTrustDocumentDetailView.as_view(),
        name='trust-admin-document-detail',
    ),
]
