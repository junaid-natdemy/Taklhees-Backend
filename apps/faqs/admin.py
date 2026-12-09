"""Django Admin registration for FAQs."""

from django.contrib import admin
from .models import FaqCategory, FaqItem


@admin.register(FaqCategory)
class FaqCategoryAdmin(admin.ModelAdmin):
    list_display = ('label', 'slug', 'icon_key', 'display_order', 'is_active', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('label', 'slug')
    ordering = ('display_order', 'id')


@admin.register(FaqItem)
class FaqItemAdmin(admin.ModelAdmin):
    list_display = ('question', 'category', 'display_order', 'is_active', 'updated_at')
    list_filter = ('category', 'is_active')
    search_fields = ('question', 'answer')
    ordering = ('category__display_order', 'display_order', 'id')
