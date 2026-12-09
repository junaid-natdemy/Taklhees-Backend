"""DRF serializers with strict layout guardrails for FAQ categories & items."""

from django.utils.text import slugify
from rest_framework import serializers

from .models import (
    MAX_HOME_CATEGORIES,
    MIN_FAQS_PER_ACTIVE_CATEGORY,
    FaqCategory,
    FaqItem,
)


class FaqItemSerializer(serializers.ModelSerializer):
    """Serializer for FAQ items enforcing 10-120 char questions and 20-360 char answers."""

    category_slug = serializers.CharField(source='category.slug', read_only=True)
    category_label = serializers.CharField(source='category.label', read_only=True)

    class Meta:
        model = FaqItem
        fields = [
            'id',
            'category',
            'category_slug',
            'category_label',
            'question',
            'answer',
            'display_order',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'category_slug', 'category_label', 'created_at', 'updated_at']

    def validate_question(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise serializers.ValidationError('Question must be at least 10 characters.')
        if len(cleaned) > 120:
            raise serializers.ValidationError('Question must be 120 characters or fewer.')
        return cleaned

    def validate_answer(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 20:
            raise serializers.ValidationError('Answer must be at least 20 characters.')
        if len(cleaned) > 360:
            raise serializers.ValidationError('Answer must be 360 characters or fewer.')
        return cleaned

    def validate(self, attrs):
        instance: FaqItem | None = self.instance
        if instance is not None and instance.is_active and instance.category.is_active:
            next_active = attrs.get('is_active', instance.is_active)
            next_category = attrs.get('category', instance.category)
            if not next_active or next_category.id != instance.category_id:
                active_count = FaqItem.objects.filter(
                    category=instance.category,
                    is_active=True,
                ).count()
                if active_count <= MIN_FAQS_PER_ACTIVE_CATEGORY:
                    raise serializers.ValidationError(
                        {
                            'is_active': (
                                f'Each active category requires at least {MIN_FAQS_PER_ACTIVE_CATEGORY} '
                                'active FAQs to keep the public layout intact.'
                            )
                        }
                    )
        return attrs


class FaqCategorySerializer(serializers.ModelSerializer):
    """Serializer for FAQ categories enforcing max 5 active categories & 24-char labels."""

    active_items_count = serializers.IntegerField(read_only=True)
    total_items_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = FaqCategory
        fields = [
            'id',
            'slug',
            'label',
            'icon_key',
            'display_order',
            'is_active',
            'active_items_count',
            'total_items_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'active_items_count', 'total_items_count', 'created_at', 'updated_at']
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
        }

    def validate_label(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError('Category label must be at least 2 characters.')
        if len(cleaned) > 24:
            raise serializers.ValidationError('Category label must be 24 characters or fewer.')
        return cleaned

    def validate(self, attrs):
        label = attrs.get('label') or (self.instance.label if self.instance else '')
        slug_val = attrs.get('slug')
        if not slug_val and label and self.instance is None:
            base_slug = slugify(label)[:32] or 'category'
            candidate = base_slug
            suffix = 1
            while FaqCategory.objects.filter(slug=candidate).exists():
                suffix_str = f'-{suffix}'
                candidate = f'{base_slug[:32 - len(suffix_str)]}{suffix_str}'
                suffix += 1
            attrs['slug'] = candidate

        next_active = attrs.get(
            'is_active',
            self.instance.is_active if self.instance else True,
        )
        if next_active:
            qs = FaqCategory.objects.filter(is_active=True)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.count() >= MAX_HOME_CATEGORIES:
                raise serializers.ValidationError(
                    {
                        'is_active': (
                            f'Maximum {MAX_HOME_CATEGORIES} active FAQ categories can be shown '
                            'on the Home page.'
                        )
                    }
                )
        return attrs
