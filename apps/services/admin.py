"""Django Admin registrations for Takhlees Business service categories and services."""

from django.contrib import admin
from .models import ServiceCategory, ServiceItem


class ServiceItemInline(admin.TabularInline):
    model = ServiceItem
    extra = 0
    fields = ['sequence_number', 'title', 'slug', 'authority', 'is_published']
    ordering = ['sequence_number', 'id']


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = [
        'sequence_number',
        'name',
        'slug',
        'is_active',
        'updated_at',
    ]
    list_editable = ['is_active']
    search_fields = ['name', 'slug', 'description', 'search_keywords']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ServiceItemInline]


@admin.register(ServiceItem)
class ServiceItemAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'category',
        'sequence_number',
        'authority',
        'is_published',
        'updated_at',
    ]
    list_filter = ['category', 'is_published']
    list_editable = ['is_published', 'sequence_number']
    search_fields = ['title', 'slug', 'authority', 'summary']
    prepopulated_fields = {'slug': ('title',)}
