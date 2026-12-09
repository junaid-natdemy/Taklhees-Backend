"""DRF serializers for public and admin Takhlees Blog APIs."""

import os
from django.utils import timezone
from rest_framework import serializers
from .models import BlogCategory, BlogPost

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.avif'}
ALLOWED_IMAGE_MIMES = {
    'image/jpeg',
    'image/png',
    'image/webp',
    'image/avif',
}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


class BlogCategorySerializer(serializers.ModelSerializer):
    """Serializer for blog categories with published article counts."""

    published_posts_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = BlogCategory
        fields = [
            'id',
            'sequence_number',
            'slug',
            'name',
            'icon_name',
            'is_active',
            'published_posts_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
        }

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) > 36:
            raise serializers.ValidationError(
                'Keep category name under 36 characters.'
            )
        return cleaned


class PublicBlogArticleSerializer(serializers.ModelSerializer):
    """Outputs the exact camelCase BlogArticle contract expected by /ae/blog & /ae/blog/[slug]."""

    id = serializers.CharField(source='slug', read_only=True)
    category = serializers.CharField(source='category.name', read_only=True)
    categoryIcon = serializers.CharField(
        source='category.icon_name', read_only=True
    )
    publishedAt = serializers.DateField(
        source='published_at', format='%Y-%m-%d', read_only=True
    )
    updatedAt = serializers.DateTimeField(
        source='updated_at', format='%Y-%m-%d', read_only=True
    )
    formattedDate = serializers.SerializerMethodField()
    readingTimeMinutes = serializers.IntegerField(
        source='reading_time_minutes', read_only=True
    )
    image = serializers.SerializerMethodField()
    imageAlt = serializers.SerializerMethodField()
    author = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()
    overviewHeading = serializers.CharField(
        source='overview_heading', read_only=True
    )
    keyTakeaway = serializers.SerializerMethodField()
    quickFacts = serializers.SerializerMethodField()
    conclusionHeading = serializers.CharField(
        source='conclusion_heading', read_only=True
    )
    conclusionContent = serializers.CharField(
        source='conclusion_content', read_only=True
    )
    keyTakeaways = serializers.JSONField(source='key_takeaways', read_only=True)
    isFeatured = serializers.BooleanField(source='is_featured', read_only=True)
    showOnHome = serializers.BooleanField(source='show_on_home', read_only=True)
    showInListing = serializers.BooleanField(
        source='show_in_listing', read_only=True
    )

    class Meta:
        model = BlogPost
        fields = [
            'id',
            'slug',
            'title',
            'excerpt',
            'content',
            'category',
            'categoryIcon',
            'publishedAt',
            'updatedAt',
            'formattedDate',
            'readingTimeMinutes',
            'image',
            'imageAlt',
            'author',
            'overviewHeading',
            'introduction',
            'keyTakeaway',
            'quickFacts',
            'sections',
            'blocks',
            'conclusionHeading',
            'conclusionContent',
            'keyTakeaways',
            'isFeatured',
            'showOnHome',
            'showInListing',
        ]

    def get_formattedDate(self, obj: BlogPost) -> str:
        # e.g. "Tue, Jun 30, 2026"
        day = obj.published_at.day
        return f"{obj.published_at.strftime('%a, %b')} {day}, {obj.published_at.year}"

    def get_image(self, obj: BlogPost) -> str:
        if obj.cover_image:
            request = self.context.get('request')
            url = obj.cover_image.url
            return request.build_absolute_uri(url) if request else url
        return obj.cover_image_url or '/images/corporate-towers.jpg'

    def get_imageAlt(self, obj: BlogPost) -> str:
        return obj.cover_image_alt or obj.title

    def get_author(self, obj: BlogPost) -> dict:
        return {
            'name': obj.author_name,
            'role': obj.author_role,
            'type': obj.author_type,
            'bio': obj.author_bio,
        }

    def get_content(self, obj: BlogPost) -> list:
        if obj.introduction:
            return obj.introduction
        return [obj.excerpt] if obj.excerpt else []

    def get_keyTakeaway(self, obj: BlogPost):
        return obj.key_takeaway if obj.key_takeaway else None

    def get_quickFacts(self, obj: BlogPost):
        return obj.quick_facts if obj.quick_facts else None


class AdminBlogPostSerializer(serializers.ModelSerializer):
    """Admin serializer supporting full structured article editing & cover image upload."""

    image = serializers.SerializerMethodField()
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    category_icon = serializers.CharField(
        source='category.icon_name', read_only=True
    )

    class Meta:
        model = BlogPost
        fields = [
            'id',
            'category',
            'category_name',
            'category_slug',
            'category_icon',
            'sequence_number',
            'slug',
            'title',
            'excerpt',
            'image',
            'cover_image',
            'cover_image_url',
            'cover_image_alt',
            'published_at',
            'scheduled_for',
            'reading_time_minutes',
            'author_name',
            'author_role',
            'author_type',
            'author_bio',
            'overview_heading',
            'introduction',
            'quick_facts',
            'key_takeaway',
            'sections',
            'blocks',
            'conclusion_heading',
            'conclusion_content',
            'key_takeaways',
            'is_featured',
            'show_on_home',
            'is_published',
            'show_in_listing',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'image',
            'category_name',
            'category_slug',
            'category_icon',
            'created_at',
            'updated_at',
        ]
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
            'cover_image': {
                'write_only': True,
                'required': False,
                'allow_null': True,
            },
        }

    def get_image(self, obj: BlogPost) -> str:
        if obj.cover_image:
            request = self.context.get('request')
            url = obj.cover_image.url
            return request.build_absolute_uri(url) if request else url
        return obj.cover_image_url or ''

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) > 140:
            raise serializers.ValidationError(
                'Keep article title under 140 characters for clean card & hero layout.'
            )
        return cleaned

    def validate_excerpt(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) > 300:
            raise serializers.ValidationError(
                'Keep excerpt under 300 characters.'
            )
        return cleaned

    def validate_cover_image(self, value):
        if not value:
            return value
        ext = os.path.splitext(value.name or '')[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise serializers.ValidationError(
                'Unsupported image extension. Allowed: JPG, JPEG, PNG, WEBP, AVIF.'
            )
        content_type = getattr(value, 'content_type', '')
        if content_type and content_type.lower() not in ALLOWED_IMAGE_MIMES:
            raise serializers.ValidationError('Unsupported image MIME type.')
        if value.size and value.size > MAX_IMAGE_BYTES:
            raise serializers.ValidationError(
                'Cover image must be 10 MB or smaller.'
            )
        return value

    def validate(self, attrs):
        next_featured = attrs.get(
            'is_featured',
            self.instance.is_featured if self.instance else False,
        )
        next_show_on_home = attrs.get(
            'show_on_home',
            self.instance.show_on_home if self.instance else False,
        )
        next_published = attrs.get(
            'is_published',
            self.instance.is_published if self.instance else True,
        )
        next_show_in_listing = attrs.get(
            'show_in_listing',
            self.instance.show_in_listing if self.instance else True,
        )
        next_scheduled_for = attrs.get(
            'scheduled_for',
            self.instance.scheduled_for if self.instance else None,
        )

        if next_featured and not next_show_in_listing:
            raise serializers.ValidationError(
                {
                    'is_featured': [
                        'SEO-only articles (hidden from /ae/blog) cannot be marked Featured.'
                    ]
                }
            )

        if next_published:
            attrs['scheduled_for'] = None
        elif next_scheduled_for is not None:
            if next_featured:
                raise serializers.ValidationError(
                    {
                        'is_featured': [
                            'Scheduled articles cannot be marked Featured until they are published.'
                        ]
                    }
                )
            if (
                'scheduled_for' in attrs
                and next_scheduled_for <= timezone.now()
            ):
                raise serializers.ValidationError(
                    {
                        'scheduled_for': [
                            'Schedule date and time must be in the future.'
                        ]
                    }
                )
            attrs['published_at'] = timezone.localdate(next_scheduled_for)
        was_featured_published = bool(
            self.instance
            and self.instance.is_featured
            and self.instance.is_published
        )
        will_be_featured_published = bool(next_featured and next_published)

        if was_featured_published != will_be_featured_published:
            other_count = (
                BlogPost.objects.filter(is_featured=True, is_published=True)
                .exclude(pk=self.instance.pk if self.instance else None)
                .count()
            )
            if will_be_featured_published and other_count >= 3:
                raise serializers.ValidationError(
                    {
                        'is_featured': [
                            'Maximum 3 Featured Insights allowed. Swap with an existing featured article.'
                        ]
                    }
                )
            if not will_be_featured_published and other_count < 3:
                raise serializers.ValidationError(
                    {
                        'is_featured': [
                            'Minimum 3 Featured Insights are required. Swap with another article instead.'
                        ]
                    }
                )

        if next_show_on_home and not next_show_in_listing:
            raise serializers.ValidationError(
                {
                    'show_on_home': [
                        'SEO-only articles (hidden from /ae/blog) cannot be shown on the Home Page Journal.'
                    ]
                }
            )
        if next_show_on_home and next_scheduled_for is not None:
            raise serializers.ValidationError(
                {
                    'show_on_home': [
                        'Scheduled articles cannot be shown on the Home Page Journal until published.'
                    ]
                }
            )

        was_home_active = bool(
            self.instance
            and self.instance.show_on_home
            and self.instance.is_published
            and self.instance.show_in_listing
        )
        will_be_home_active = bool(
            next_show_on_home and next_published and next_show_in_listing
        )
        if was_home_active != will_be_home_active:
            other_home_count = (
                BlogPost.objects.filter(
                    show_on_home=True,
                    is_published=True,
                    show_in_listing=True,
                )
                .exclude(pk=self.instance.pk if self.instance else None)
                .count()
            )
            if will_be_home_active and other_home_count >= 9:
                raise serializers.ValidationError(
                    {
                        'show_on_home': [
                            'Maximum 9 articles allowed on the Home Page Journal. Replace one of the existing Home articles.'
                        ]
                    }
                )
            if not will_be_home_active and other_home_count < 6:
                total_eligible = BlogPost.objects.filter(
                    is_published=True, show_in_listing=True
                ).count()
                if total_eligible >= 6:
                    raise serializers.ValidationError(
                        {
                            'show_on_home': [
                                'Minimum 6 articles must remain visible on the Home Page Journal.'
                            ]
                        }
                    )

        return attrs
