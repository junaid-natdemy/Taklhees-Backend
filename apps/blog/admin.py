"""Django admin registrations for Takhlees Blog."""

from django.contrib import admin
from .models import BlogCategory, BlogPost


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['sequence_number', 'name', 'slug', 'icon_name', 'is_active']
    list_filter = ['is_active', 'icon_name']
    search_fields = ['name', 'slug']
    ordering = ['sequence_number', 'id']


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = [
        'published_at',
        'title',
        'category',
        'is_featured',
        'is_published',
    ]
    list_filter = ['category', 'is_featured', 'is_published']
    search_fields = ['title', 'slug', 'excerpt', 'author_name']
    ordering = ['-published_at', 'sequence_number']
