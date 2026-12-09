"""URL routing for public and admin Takhlees Blog APIs."""

from django.urls import path
from .views import (
    AdminBlogCategoryDetailView,
    AdminBlogCategoryListCreateView,
    AdminBlogInlineImageUploadView,
    AdminBlogPostDetailView,
    AdminBlogPostListCreateView,
    AdminBlogSwapFeaturedView,
    AdminBlogSwapHomeView,
    PublicBlogArticleDetailView,
    PublicBlogArticleListView,
)

urlpatterns = [
    path(
        'articles/',
        PublicBlogArticleListView.as_view(),
        name='blog-public-article-list',
    ),
    path(
        'articles/<slug:slug>/',
        PublicBlogArticleDetailView.as_view(),
        name='blog-public-article-detail',
    ),
    path(
        'admin/category-list',
        AdminBlogCategoryListCreateView.as_view(),
        name='blog-admin-category-list',
    ),
    path(
        'admin/categories/<int:pk>',
        AdminBlogCategoryDetailView.as_view(),
        name='blog-admin-category-detail',
    ),
    path(
        'admin/upload-image',
        AdminBlogInlineImageUploadView.as_view(),
        name='blog-admin-upload-image',
    ),
    path(
        'admin/posts',
        AdminBlogPostListCreateView.as_view(),
        name='blog-admin-post-list',
    ),
    path(
        'admin/posts/swap-featured',
        AdminBlogSwapFeaturedView.as_view(),
        name='blog-admin-swap-featured',
    ),
    path(
        'admin/posts/swap-home',
        AdminBlogSwapHomeView.as_view(),
        name='blog-admin-swap-home',
    ),
    path(
        'admin/posts/<int:pk>',
        AdminBlogPostDetailView.as_view(),
        name='blog-admin-post-detail',
    ),
]
