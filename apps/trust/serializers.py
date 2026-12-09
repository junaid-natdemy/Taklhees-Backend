"""DRF serializers for Trust & Certificates endpoints."""

import os
from rest_framework import serializers
from .models import TrustCategory, TrustDocument

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.avif'}
ALLOWED_IMAGE_MIMES = {
    'image/jpeg',
    'image/png',
    'image/webp',
    'image/avif',
}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_ACTIVE_CATEGORIES = 5


class TrustCategorySerializer(serializers.ModelSerializer):
    """Serializer for Trust & Recognition categories with responsive limits."""

    active_documents_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = TrustCategory
        fields = [
            'id',
            'slug',
            'label',
            'display_order',
            'is_active',
            'active_documents_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
        }

    def validate_label(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError('Category label is required.')
        if len(cleaned) > 24:
            raise serializers.ValidationError(
                'Keep category label under 24 characters for responsive tabs.'
            )
        return cleaned

    def validate(self, attrs):
        next_active = attrs.get(
            'is_active',
            self.instance.is_active if self.instance else True,
        )
        if next_active:
            other_active = (
                TrustCategory.objects.filter(is_active=True)
                .exclude(pk=self.instance.pk if self.instance else None)
                .count()
            )
            if other_active >= MAX_ACTIVE_CATEGORIES:
                raise serializers.ValidationError(
                    {
                        'is_active': [
                            f'Maximum {MAX_ACTIVE_CATEGORIES} active categories allowed to protect responsive layout.'
                        ]
                    }
                )
        return attrs


class TrustDocumentSerializer(serializers.ModelSerializer):
    """Serializer for certificates & recognition documents with strict limits."""

    image = serializers.SerializerMethodField()
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    category_label = serializers.CharField(source='category.label', read_only=True)
    clear_image = serializers.BooleanField(write_only=True, required=False, default=False)

    class Meta:
        model = TrustDocument
        fields = [
            'id',
            'category',
            'category_slug',
            'category_label',
            'title',
            'badge_label',
            'issuer',
            'description',
            'issue_date',
            'valid_until',
            'ref_no',
            'image',
            'certificate_image',
            'clear_image',
            'display_order',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'certificate_image': {'required': False, 'allow_null': True, 'write_only': True},
        }

    def get_image(self, obj: TrustDocument) -> str:
        if not obj.certificate_image:
            return ''
        url = obj.certificate_image.url
        request = self.context.get('request')
        if request and url.startswith('/'):
            return request.build_absolute_uri(url)
        return url

    def _validate_max_len(self, value: str, max_len: int, label: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError(f'{label} is required.')
        if len(cleaned) > max_len:
            raise serializers.ValidationError(
                f'Keep {label.lower()} under {max_len} characters.'
            )
        return cleaned

    def validate_title(self, value: str) -> str:
        return self._validate_max_len(value, 56, 'Title')

    def validate_badge_label(self, value: str) -> str:
        return self._validate_max_len(value, 28, 'Badge label')

    def validate_issuer(self, value: str) -> str:
        return self._validate_max_len(value, 60, 'Issuing authority')

    def validate_description(self, value: str) -> str:
        return self._validate_max_len(value, 220, 'Description')

    def validate_issue_date(self, value: str) -> str:
        return self._validate_max_len(value, 24, 'Issue date')

    def validate_valid_until(self, value: str) -> str:
        return self._validate_max_len(value, 24, 'Valid until')

    def validate_ref_no(self, value: str) -> str:
        return self._validate_max_len(value, 24, 'Reference number')

    def validate_certificate_image(self, value):
        if value is None:
            return value
        if value.size > MAX_IMAGE_BYTES:
            raise serializers.ValidationError('Image file must be 10MB or smaller.')
        ext = os.path.splitext(value.name or '')[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise serializers.ValidationError(
                'Unsupported image format. Allowed: JPG, PNG, WEBP, AVIF.'
            )
        content_type = getattr(value, 'content_type', '') or ''
        if content_type and content_type.lower() not in ALLOWED_IMAGE_MIMES:
            raise serializers.ValidationError('Unsupported image MIME type.')
        return value

    def update(self, instance: TrustDocument, validated_data):
        clear_image = validated_data.pop('clear_image', False)
        new_image = validated_data.get('certificate_image')
        if clear_image and not new_image:
            if instance.certificate_image:
                instance.certificate_image.delete(save=False)
            instance.certificate_image = None
        elif new_image and instance.certificate_image:
            instance.certificate_image.delete(save=False)
        return super().update(instance, validated_data)
