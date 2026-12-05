"""Django admin registration for PageContent, PageSection, and PageSectionMedia."""

from django.contrib import admin
from .models import PageContent, PageSection, PageSectionMedia


@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    list_display = ('display_order', 'title', 'slug', 'route', 'updated_at')
    ordering = ('display_order', 'id')
    search_fields = ('title', 'slug', 'route')


@admin.register(PageSection)
class PageSectionAdmin(admin.ModelAdmin):
    list_display = ('page', 'display_order', 'section_key', 'title', 'updated_at')
    list_filter = ('page',)
    ordering = ('page__display_order', 'display_order', 'id')


@admin.register(PageSectionMedia)
class PageSectionMediaAdmin(admin.ModelAdmin):
    list_display = ('section', 'slot_key', 'updated_at')
