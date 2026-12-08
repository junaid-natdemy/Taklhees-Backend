"""Django admin configuration for Takhlees Business careers."""

from django.contrib import admin

from .models import JobApplication, JobOpening


@admin.register(JobOpening)
class JobOpeningAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'department',
        'location',
        'employment_type',
        'is_featured',
        'is_new',
        'is_published',
        'is_active',
        'display_order',
        'published_at',
    )
    list_filter = (
        'is_published',
        'is_active',
        'is_featured',
        'is_new',
        'employment_type',
        'department',
        'location',
    )
    search_fields = ('title', 'department', 'location', 'summary', 'description')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('-is_featured', 'display_order', '-published_at')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'reference_code',
        'full_name',
        'email',
        'job_title_snapshot',
        'current_location',
        'status',
        'created_at',
    )
    list_filter = ('status', 'job')
    search_fields = ('reference_code', 'full_name', 'email', 'job_title_snapshot')
    readonly_fields = (
        'reference_code',
        'job',
        'job_title_snapshot',
        'cv_original_name',
        'cv_size_bytes',
        'created_at',
        'updated_at',
    )
    ordering = ('-created_at',)
