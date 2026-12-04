"""Django admin registration for Branch model."""

from django.contrib import admin
from .models import Branch


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('sequence_number', 'name', 'country', 'is_featured', 'is_active', 'updated_at')
    list_filter = ('country', 'is_featured', 'is_active')
    search_fields = ('name', 'slug', 'address', 'phone', 'email')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('sequence_number', 'id')
