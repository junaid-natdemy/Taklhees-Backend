"""Django Admin registration for Contact Enquiries & Service Proposals."""

from django.contrib import admin
from .models import (
    ContactEnquiry,
    NewsletterSubscriber,
    ProposalAttachment,
    ServiceProposal,
)


class ProposalAttachmentInline(admin.TabularInline):
    model = ProposalAttachment
    extra = 0
    readonly_fields = ['original_name', 'content_type', 'file_size', 'uploaded_at']


@admin.register(ContactEnquiry)
class ContactEnquiryAdmin(admin.ModelAdmin):
    list_display = ['reference_code', 'full_name', 'email', 'country', 'branch_name', 'status', 'priority', 'created_at']
    list_filter = ['status', 'priority', 'branch_slug', 'created_at']
    search_fields = ['reference_code', 'full_name', 'email', 'phone', 'country', 'branch_name']


@admin.register(ServiceProposal)
class ServiceProposalAdmin(admin.ModelAdmin):
    list_display = ['reference_code', 'full_name', 'service', 'emirate', 'status', 'priority', 'created_at']
    list_filter = ['status', 'priority', 'emirate', 'created_at']
    search_fields = ['reference_code', 'full_name', 'email', 'phone', 'service']
    inlines = [ProposalAttachmentInline]


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ['email', 'status', 'source', 'subscribed_at']
    list_filter = ['status', 'subscribed_at']
    search_fields = ['email', 'source']
