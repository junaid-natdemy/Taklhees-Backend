"""DRF serializers for public and admin Takhlees Gallery endpoints."""

import os
from rest_framework import serializers
from .models import GalleryCategory, GalleryItem

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.avif'}
ALLOWED_IMAGE_MIMES = {
    'image/jpeg',
    'image/png',
    'image/webp',
    'image/avif',
}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


class GalleryCategorySerializer(serializers.ModelSerializer):
    """Serializer for gallery categories with published photo count."""

    published_items_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = GalleryCategory
        fields = [
            'id',
            'sequence_number',
            'slug',
            'title',
            'description',
            'is_active',
            'published_items_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
        }

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) > 28:
            raise serializers.ValidationError(
                'Keep category title under 28 characters so navigation tabs stay responsive.'
            )
        return cleaned

    def validate_description(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) > 140:
            raise serializers.ValidationError(
                'Keep category description under 140 characters.'
            )
        return cleaned

    def validate(self, attrs):
        next_active = attrs.get(
            'is_active',
            self.instance.is_active if self.instance else True,
        )
        if next_active:
            other_active = (
                GalleryCategory.objects.filter(is_active=True)
                .exclude(pk=self.instance.pk if self.instance else None)
                .count()
            )
            if other_active >= 6:
                raise serializers.ValidationError(
                    {
                        'is_active': [
                            'Maximum 6 active category tabs allowed on /ae/gallery. Hide an existing category first.'
                        ]
                    }
                )
        return attrs


class GalleryItemSerializer(serializers.ModelSerializer):
    """Serializer for gallery photos with image validation and URL resolution."""

    image = serializers.SerializerMethodField()
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    category_title = serializers.CharField(source='category.title', read_only=True)

    class Meta:
        model = GalleryItem
        fields = [
            'id',
            'category',
            'category_slug',
            'category_title',
            'sequence_number',
            'slug',
            'title',
            'alt_text',
            'image',
            'image_file',
            'image_url',
            'object_position',
            'is_featured',
            'is_published',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'image',
            'category_slug',
            'category_title',
            'created_at',
            'updated_at',
        ]
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
            'image_file': {'write_only': True, 'required': False, 'allow_null': True},
        }

    def get_image(self, obj: GalleryItem) -> str:
        if obj.image_file:
            request = self.context.get('request')
            url = obj.image_file.url
            return request.build_absolute_uri(url) if request else url
        return obj.image_url or ''

    def validate_image_file(self, value):
        if not value:
            return value
        ext = os.path.splitext(value.name or '')[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise serializers.ValidationError(
                'Unsupported image extension. Allowed: JPG, JPEG, PNG, WEBP, AVIF.'
            )
        content_type = getattr(value, 'content_type', '')
        if content_type and content_type.lower() not in ALLOWED_IMAGE_MIMES:
            raise serializers.ValidationError(
                'Unsupported image MIME type.'
            )
        if value.size and value.size > MAX_IMAGE_BYTES:
            raise serializers.ValidationError(
                'Image file must be 10 MB or smaller.'
            )
        return value

    def validate(self, attrs):
        image_file = attrs.get('image_file')
        image_url = attrs.get('image_url')
        if not self.instance and not image_file and not image_url:
            raise serializers.ValidationError(
                {'image_file': ['Provide either an uploaded image file or an image path.']}
            )

        # Enforce exact 8 published Hero Featured photos (min=8, max=8)
        next_featured = attrs.get(
            'is_featured',
            self.instance.is_featured if self.instance else False,
        )
        next_published = attrs.get(
            'is_published',
            self.instance.is_published if self.instance else True,
        )
        was_featured_published = bool(
            self.instance
            and self.instance.is_featured
            and self.instance.is_published
        )
        will_be_featured_published = bool(next_featured and next_published)

        if was_featured_published != will_be_featured_published:
            other_count = (
                GalleryItem.objects.filter(is_featured=True, is_published=True)
                .exclude(pk=self.instance.pk if self.instance else None)
                .count()
            )
            if will_be_featured_published and other_count >= 8:
                raise serializers.ValidationError(
                    {
                        'is_featured': [
                            'Maximum 8 Hero Featured photos allowed. Swap with an existing featured photo.'
                        ]
                    }
                )
            if not will_be_featured_published and other_count < 8:
                raise serializers.ValidationError(
                    {
                        'is_featured': [
                            'Minimum 8 Hero Featured photos are required. Feature or swap another photo instead.'
                        ]
                    }
                )

        return attrs
