"""URL routing for FAQ APIs (supports both slash and no-slash for Next.js proxy)."""

from django.urls import path
from .views import (
    AdminFaqCategoryDetailView,
    AdminFaqCategoryListCreateView,
    AdminFaqItemDetailView,
    AdminFaqItemListCreateView,
    PublicFaqListView,
)

urlpatterns = [
    path('public', PublicFaqListView.as_view(), name='faqs-public-noslash'),
    path('public/', PublicFaqListView.as_view(), name='faqs-public'),
    path('admin/categories', AdminFaqCategoryListCreateView.as_view(), name='faqs-admin-cat-list-noslash'),
    path('admin/categories/', AdminFaqCategoryListCreateView.as_view(), name='faqs-admin-cat-list'),
    path('admin/categories/<int:pk>', AdminFaqCategoryDetailView.as_view(), name='faqs-admin-cat-detail-noslash'),
    path('admin/categories/<int:pk>/', AdminFaqCategoryDetailView.as_view(), name='faqs-admin-cat-detail'),
    path('admin/items', AdminFaqItemListCreateView.as_view(), name='faqs-admin-item-list-noslash'),
    path('admin/items/', AdminFaqItemListCreateView.as_view(), name='faqs-admin-item-list'),
    path('admin/items/<int:pk>', AdminFaqItemDetailView.as_view(), name='faqs-admin-item-detail-noslash'),
    path('admin/items/<int:pk>/', AdminFaqItemDetailView.as_view(), name='faqs-admin-item-detail'),
]
