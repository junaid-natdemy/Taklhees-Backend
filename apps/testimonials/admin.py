from django.contrib import admin
from .models import Testimonial


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = (
        'display_order',
        'name',
        'rating',
        'source',
        'status',
        'country',
        'is_active',
        'created_at',
    )
    list_filter = ('source', 'status', 'country', 'is_active', 'rating')
    search_fields = ('name', 'role', 'quote')
    ordering = ('display_order', '-created_at', 'id')
