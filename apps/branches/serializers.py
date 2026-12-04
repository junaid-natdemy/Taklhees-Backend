"""Serializers for Takhlees Business branches."""

from pathlib import Path
from rest_framework import serializers
from .models import Branch

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_IMAGE_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp'}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


class BranchSerializer(serializers.ModelSerializer):
    """Serializer for creating, updating, and listing Takhlees branches."""

    image = serializers.SerializerMethodField(read_only=True)
    slug = serializers.SlugField(required=False, allow_blank=True)
    name = serializers.CharField(max_length=80)
    location_label = serializers.CharField(max_length=80, required=False, allow_blank=True)
    description = serializers.CharField(max_length=280, required=False, allow_blank=True)
    address = serializers.CharField(max_length=220, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    email = serializers.EmailField(max_length=120, required=False, allow_blank=True)
    working_hours = serializers.CharField(max_length=80, required=False, allow_blank=True)

    class Meta:
        model = Branch
        fields = [
            'id',
            'name',
            'slug',
            'sequence_number',
            'country',
            'location_label',
            'description',
            'phone',
            'email',
            'address',
            'working_hours',
            'google_maps_url',
            'image',
            'image_file',
            'image_path',
            'hero_image_path',
            'hero_image_position',
            'image_framing',
            'services',
            'is_featured',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'image', 'created_at', 'updated_at']

    def get_image(self, obj: Branch) -> str:
        return obj.resolved_image

    def validate_image_file(self, value):
        if not value:
            return value
        ext = Path(value.name).suffix.lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise serializers.ValidationError(
                'Unsupported image format. Please upload JPG, PNG, or WebP.'
            )
        content_type = getattr(value, 'content_type', '')
        if content_type and content_type.lower() not in ALLOWED_IMAGE_CONTENT_TYPES:
            raise serializers.ValidationError(
                'Invalid image MIME type. Allowed: image/jpeg, image/png, image/webp.'
            )
        if value.size > MAX_IMAGE_SIZE_BYTES:
            raise serializers.ValidationError(
                'Image file is too large. Maximum allowed size is 5 MB.'
            )
        return value

    def validate_slug(self, value: str) -> str:
        cleaned = value.strip().lower()
        if not cleaned:
            return ''
        qs = Branch.objects.filter(slug=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError('A branch with this slug already exists.')
        return cleaned
