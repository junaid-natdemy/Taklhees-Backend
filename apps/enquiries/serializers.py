"""DRF serializers for public and admin Contact Enquiries & Service Proposals."""

import os
from rest_framework import serializers
from .models import (
    ContactEnquiry,
    NewsletterSubscriber,
    ProposalAttachment,
    ServiceProposal,
)

ALLOWED_ATTACHMENT_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png'}
ALLOWED_ATTACHMENT_MIMES = {
    'application/pdf',
    'image/jpeg',
    'image/jpg',
    'image/png',
}
MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_ATTACHMENTS = 5


class PublicContactEnquirySerializer(serializers.ModelSerializer):
    """Validates and stores a public contact enquiry submission."""

    class Meta:
        model = ContactEnquiry
        fields = [
            'id',
            'reference_code',
            'full_name',
            'email',
            'phone',
            'country',
            'branch_name',
            'branch_slug',
            'service',
            'message',
        ]
        read_only_fields = ['id', 'reference_code']

    def validate_full_name(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError('Please enter your full name.')
        return cleaned

    def validate_phone(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 6:
            raise serializers.ValidationError(
                'Please enter a valid phone or WhatsApp number.'
            )
        return cleaned

    def validate_message(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise serializers.ValidationError(
                'Please describe your enquiry (at least 10 characters).'
            )
        return cleaned


class AdminContactEnquirySerializer(serializers.ModelSerializer):
    """Admin CRM serializer for viewing & updating contact enquiries."""

    class Meta:
        model = ContactEnquiry
        fields = [
            'id',
            'reference_code',
            'full_name',
            'email',
            'phone',
            'country',
            'branch_name',
            'branch_slug',
            'service',
            'message',
            'status',
            'priority',
            'admin_notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'reference_code',
            'full_name',
            'email',
            'phone',
            'country',
            'branch_name',
            'branch_slug',
            'service',
            'message',
            'created_at',
            'updated_at',
        ]


class PublicNewsletterSubscribeSerializer(serializers.Serializer):
    """Validates a Business Briefing email subscription."""

    email = serializers.EmailField(max_length=254)
    source = serializers.CharField(
        max_length=64, required=False, default='business-briefing'
    )

    def validate_email(self, value: str) -> str:
        return value.strip().lower()


class AdminNewsletterSubscriberSerializer(serializers.ModelSerializer):
    """Admin CRM serializer for viewing & updating Business Briefing subscribers."""

    class Meta:
        model = NewsletterSubscriber
        fields = [
            'id',
            'email',
            'status',
            'source',
            'subscribed_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'email', 'source', 'subscribed_at', 'updated_at']


class ProposalAttachmentSerializer(serializers.ModelSerializer):
    """Serializes uploaded proposal documents with absolute download URLs."""

    file_url = serializers.SerializerMethodField()

    class Meta:
        model = ProposalAttachment
        fields = [
            'id',
            'original_name',
            'content_type',
            'file_size',
            'file_url',
            'uploaded_at',
        ]

    def get_file_url(self, obj: ProposalAttachment) -> str:
        if not obj.file:
            return ''
        request = self.context.get('request')
        url = obj.file.url
        return request.build_absolute_uri(url) if request else url


class PublicServiceProposalSerializer(serializers.ModelSerializer):
    """Validates and stores a public service proposal request with optional attachments."""

    attachments = ProposalAttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = ServiceProposal
        fields = [
            'id',
            'reference_code',
            'full_name',
            'email',
            'phone',
            'nationality',
            'emirate',
            'service',
            'category',
            'message',
            'attachments',
        ]
        read_only_fields = ['id', 'reference_code', 'attachments']

    def validate_full_name(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError('Please enter your full name.')
        return cleaned

    def validate_phone(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 6:
            raise serializers.ValidationError(
                'Please enter a valid WhatsApp or phone number.'
            )
        return cleaned

    def validate_message(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise serializers.ValidationError(
                'Please describe your requirements (at least 10 characters).'
            )
        return cleaned


def validate_proposal_files(files: list) -> None:
    """Validate uploaded proposal files against count, size, extension, and MIME type."""
    if len(files) > MAX_ATTACHMENTS:
        raise serializers.ValidationError(
            {'attachments': [f'You can upload up to {MAX_ATTACHMENTS} files.']}
        )

    for f in files:
        ext = os.path.splitext(f.name or '')[1].lower()
        if ext not in ALLOWED_ATTACHMENT_EXTENSIONS:
            raise serializers.ValidationError(
                {
                    'attachments': [
                        f'"{f.name}" must be a PDF, JPG, or PNG file.'
                    ]
                }
            )
        content_type = getattr(f, 'content_type', '')
        if content_type and content_type.lower() not in ALLOWED_ATTACHMENT_MIMES:
            raise serializers.ValidationError(
                {'attachments': [f'Invalid file type for "{f.name}".']}
            )
        if f.size and f.size > MAX_ATTACHMENT_BYTES:
            raise serializers.ValidationError(
                {
                    'attachments': [
                        f'"{f.name}" exceeds the 10 MB per-file limit.'
                    ]
                }
            )


class AdminServiceProposalSerializer(serializers.ModelSerializer):
    """Admin CRM serializer for viewing & updating service proposals."""

    attachments = ProposalAttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = ServiceProposal
        fields = [
            'id',
            'reference_code',
            'full_name',
            'email',
            'phone',
            'nationality',
            'emirate',
            'service',
            'category',
            'message',
            'status',
            'priority',
            'admin_notes',
            'attachments',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'reference_code',
            'full_name',
            'email',
            'phone',
            'nationality',
            'emirate',
            'service',
            'category',
            'message',
            'attachments',
            'created_at',
            'updated_at',
        ]
