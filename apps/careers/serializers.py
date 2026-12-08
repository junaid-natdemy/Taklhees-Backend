"""Serializers for Takhlees Business career opportunities and applications."""

import os
from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import JobApplication, JobOpening

MAX_CV_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_CV_EXTENSIONS = {'.pdf', '.doc', '.docx'}
ALLOWED_CV_MIME_TYPES = {
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
}


def _clean_string_list(value):
    if value is None:
        return []
    if not isinstance(value, list):
        raise serializers.ValidationError('Must be a list of strings.')
    return [str(item).strip() for item in value if str(item).strip()]


class JobOpeningPublicSerializer(serializers.ModelSerializer):
    """Public serializer for active and published job openings."""

    employment_type_label = serializers.CharField(
        source='get_employment_type_display',
        read_only=True,
    )

    class Meta:
        model = JobOpening
        fields = [
            'id',
            'title',
            'slug',
            'department',
            'location',
            'employment_type',
            'employment_type_label',
            'summary',
            'description',
            'responsibilities',
            'qualifications',
            'skills',
            'experience_requirements',
            'benefits',
            'additional_info',
            'application_url',
            'icon',
            'is_new',
            'is_featured',
            'published_at',
            'display_order',
        ]
        read_only_fields = fields


class JobOpeningAdminSerializer(serializers.ModelSerializer):
    """Admin serializer for full job opening management."""

    employment_type_label = serializers.CharField(
        source='get_employment_type_display',
        read_only=True,
    )

    class Meta:
        model = JobOpening
        fields = [
            'id',
            'title',
            'slug',
            'department',
            'location',
            'employment_type',
            'employment_type_label',
            'summary',
            'description',
            'responsibilities',
            'qualifications',
            'skills',
            'experience_requirements',
            'benefits',
            'additional_info',
            'application_url',
            'icon',
            'is_new',
            'is_featured',
            'is_active',
            'is_published',
            'published_at',
            'display_order',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'employment_type_label', 'created_at', 'updated_at']
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
        }

    def validate_responsibilities(self, value):
        return _clean_string_list(value)

    def validate_qualifications(self, value):
        return _clean_string_list(value)

    def validate_skills(self, value):
        return _clean_string_list(value)

    def validate_benefits(self, value):
        return _clean_string_list(value)


class JobApplicationCreateSerializer(serializers.ModelSerializer):
    """Public serializer for submitting a candidate application with CV upload."""

    job_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = JobApplication
        fields = [
            'id',
            'reference_code',
            'job_id',
            'job_title_snapshot',
            'full_name',
            'email',
            'phone',
            'current_location',
            'years_of_experience',
            'notice_period',
            'cover_letter',
            'cv_file',
            'status',
            'created_at',
        ]
        read_only_fields = ['id', 'reference_code', 'job_title_snapshot', 'status', 'created_at']

    def validate_job_id(self, value):
        job = JobOpening.objects.filter(pk=value, is_active=True, is_published=True).first()
        if not job:
            raise serializers.ValidationError('Selected job opening is not available.')
        self._resolved_job = job
        return value

    def validate_full_name(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError('Please enter your full name.')
        return cleaned

    def validate_phone(self, value):
        cleaned = value.strip()
        if len(cleaned) < 6:
            raise serializers.ValidationError('Please enter a valid phone number.')
        return cleaned

    def validate_current_location(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError('Please enter your current location.')
        return cleaned

    def validate_cover_letter(self, value):
        cleaned = (value or '').strip()
        if len(cleaned) > 2000:
            raise serializers.ValidationError('Cover letter must be 2,000 characters or fewer.')
        return cleaned

    def validate_cv_file(self, file_obj):
        if not file_obj:
            raise serializers.ValidationError('Please upload your CV or resume.')

        ext = os.path.splitext(file_obj.name or '')[1].lower()
        if ext not in ALLOWED_CV_EXTENSIONS:
            raise serializers.ValidationError(
                'Unsupported file format. Please upload a PDF, DOC, or DOCX file.'
            )

        content_type = getattr(file_obj, 'content_type', '') or ''
        if content_type and content_type not in ALLOWED_CV_MIME_TYPES:
            raise serializers.ValidationError(
                'Invalid file MIME type. Please upload a valid PDF, DOC, or DOCX file.'
            )

        if file_obj.size > MAX_CV_BYTES:
            raise serializers.ValidationError('CV file size must not exceed 10 MB.')

        return file_obj

    def validate(self, attrs):
        job = getattr(self, '_resolved_job', None)
        email = (attrs.get('email') or '').strip().lower()
        if job and email:
            cutoff = timezone.now() - timedelta(minutes=10)
            recent_exists = JobApplication.objects.filter(
                job=job,
                email__iexact=email,
                created_at__gte=cutoff,
            ).exists()
            if recent_exists:
                raise serializers.ValidationError(
                    'An application for this position with this email was already submitted recently.'
                )
        attrs['email'] = email
        return attrs

    def create(self, validated_data):
        validated_data.pop('job_id', None)
        job = self._resolved_job
        cv_file = validated_data['cv_file']
        return JobApplication.objects.create(
            job=job,
            job_title_snapshot=job.title,
            cv_original_name=(cv_file.name or '')[:255],
            cv_size_bytes=cv_file.size or 0,
            **validated_data,
        )


class JobApplicationAdminSerializer(serializers.ModelSerializer):
    """Admin serializer for reviewing candidate applications."""

    class Meta:
        model = JobApplication
        fields = [
            'id',
            'reference_code',
            'job',
            'job_title_snapshot',
            'full_name',
            'email',
            'phone',
            'current_location',
            'years_of_experience',
            'notice_period',
            'cover_letter',
            'cv_file',
            'cv_original_name',
            'cv_size_bytes',
            'status',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'reference_code',
            'job',
            'job_title_snapshot',
            'cv_original_name',
            'cv_size_bytes',
            'created_at',
            'updated_at',
        ]
