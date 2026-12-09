from django.contrib import admin
from .models import TrustCategory, TrustDocument


@admin.register(TrustCategory)
class TrustCategoryAdmin(admin.ModelAdmin):
    list_display = ('display_order', 'label', 'slug', 'is_active', 'updated_at')
    list_filter = ('is_active',)
    ordering = ('display_order', 'id')


@admin.register(TrustDocument)
class TrustDocumentAdmin(admin.ModelAdmin):
    list_display = ('display_order', 'title', 'category', 'issuer', 'ref_no', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('title', 'issuer', 'ref_no')
    ordering = ('display_order', 'id')
