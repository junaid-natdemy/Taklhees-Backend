"""Django admin registrations for Takhlees Gallery."""

from django.contrib import admin
from .models import GalleryCategory, GalleryItem


@admin.register(GalleryCategory)
class GalleryCategoryAdmin(admin.ModelAdmin):
    list_display = ['sequence_number', 'title', 'slug', 'is_active', 'updated_at']
    list_filter = ['is_active']
    search_fields = ['title', 'slug']
    ordering = ['sequence_number', 'id']


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = [
        'sequence_number',
        'title',
        'category',
        'is_featured',
        'is_published',
        'updated_at',
    ]
    list_filter = ['category', 'is_featured', 'is_published']
    search_fields = ['title', 'alt_text', 'slug']
    ordering = ['sequence_number', 'id']
