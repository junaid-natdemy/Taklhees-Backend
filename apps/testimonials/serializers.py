"""Serializers & strict per-column sequential ordering for Success Stories."""

from pathlib import Path
from django.db import transaction
from rest_framework import serializers
from .models import Testimonial

ALLOWED_AVATAR_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_AVATAR_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp'}
MAX_ADMIN_AVATAR_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_PUBLIC_AVATAR_BYTES = 3 * 1024 * 1024  # 3 MB
VALID_COLUMNS = (1, 2, 3)


def resequence_column(
    column: int,
    placed_obj: Testimonial | None = None,
    desired_order: int | None = None,
) -> None:
    """Maintain contiguous 1..N `display_order` values for approved stories in a column."""
    qs = Testimonial.objects.filter(
        column=column,
        status=Testimonial.StatusChoices.APPROVED,
    )
    if placed_obj is not None:
        qs = qs.exclude(pk=placed_obj.pk)

    ordered = list(qs.order_by('display_order', 'id'))
    if placed_obj is not None and placed_obj.status == Testimonial.StatusChoices.APPROVED:
        insert_idx = max(
            0,
            min(len(ordered), (desired_order or (len(ordered) + 1)) - 1),
        )
        ordered.insert(insert_idx, placed_obj)

    to_update = []
    for idx, item in enumerate(ordered, start=1):
        if item.display_order != idx:
            item.display_order = idx
            to_update.append(item)
    if to_update:
        Testimonial.objects.bulk_update(to_update, ['display_order'])


def validate_avatar_upload(value, max_bytes: int = MAX_ADMIN_AVATAR_BYTES):
    """Validate uploaded circular avatar extension, MIME type, and file size."""
    if not value:
        return value
    ext = Path(value.name).suffix.lower()
    if ext not in ALLOWED_AVATAR_EXTENSIONS:
        raise serializers.ValidationError(
            'Unsupported image format. Please upload JPG, PNG, or WebP.'
        )
    content_type = getattr(value, 'content_type', '')
    if content_type and content_type.lower() not in ALLOWED_AVATAR_CONTENT_TYPES:
        raise serializers.ValidationError(
            'Invalid image MIME type. Allowed: image/jpeg, image/png, image/webp.'
        )
    if value.size > max_bytes:
        limit_mb = max_bytes // (1024 * 1024)
        raise serializers.ValidationError(
            f'Image file is too large. Maximum allowed size is {limit_mb} MB.'
        )
    return value


def clean_quote_value(value: str) -> str:
    cleaned = ' '.join((value or '').split())
    if len(cleaned) < 12:
        raise serializers.ValidationError(
            'Please write at least 12 characters for the testimonial.'
        )
    if len(cleaned) > 280:
        raise serializers.ValidationError(
            'Testimonial text must be 280 characters or fewer.'
        )
    return cleaned


def clean_rating_value(value: int) -> int:
    if value < 1 or value > 5:
        raise serializers.ValidationError('Rating must be between 1 and 5 stars.')
    return value


class TestimonialAdminSerializer(serializers.ModelSerializer):
    """Full serializer for admin CRUD & moderation with strict column ordering."""

    avatar = serializers.SerializerMethodField(read_only=True)
    initials = serializers.SerializerMethodField(read_only=True)
    remove_avatar = serializers.BooleanField(
        required=False, default=False, write_only=True
    )

    name = serializers.CharField(min_length=2, max_length=60)
    role = serializers.CharField(
        max_length=80, required=False, allow_blank=True, default=''
    )
    quote = serializers.CharField(max_length=280)
    rating = serializers.IntegerField(min_value=1, max_value=5, default=5)
    column = serializers.IntegerField(min_value=1, max_value=3, required=False, default=1)
    display_order = serializers.IntegerField(
        min_value=1, max_value=9999, required=False
    )

    class Meta:
        model = Testimonial
        fields = [
            'id',
            'name',
            'role',
            'quote',
            'rating',
            'icon',
            'avatar',
            'avatar_file',
            'avatar_path',
            'remove_avatar',
            'initials',
            'country',
            'column',
            'source',
            'status',
            'display_order',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'avatar',
            'initials',
            'created_at',
            'updated_at',
        ]

    def get_avatar(self, obj: Testimonial) -> str:
        return obj.resolved_avatar

    def get_initials(self, obj: Testimonial) -> str:
        return obj.resolved_initials

    def validate_name(self, value: str) -> str:
        cleaned = ' '.join((value or '').split())
        if len(cleaned) < 2:
            raise serializers.ValidationError('Name must be at least 2 characters.')
        return cleaned

    def validate_role(self, value: str) -> str:
        return ' '.join((value or '').split())

    def validate_quote(self, value: str) -> str:
        return clean_quote_value(value)

    def validate_rating(self, value: int) -> int:
        return clean_rating_value(value)

    def validate_column(self, value: int) -> int:
        if value not in VALID_COLUMNS:
            raise serializers.ValidationError('Column must be 1, 2, or 3.')
        return value

    def validate_avatar_file(self, value):
        return validate_avatar_upload(value, MAX_ADMIN_AVATAR_BYTES)

    def validate(self, attrs):
        target_column = attrs.get(
            'column',
            self.instance.column if self.instance else 1,
        )
        target_status = attrs.get(
            'status',
            self.instance.status if self.instance else Testimonial.StatusChoices.APPROVED,
        )

        # Only approved stories occupy sequential display_order positions inside a column
        if target_status == Testimonial.StatusChoices.APPROVED:
            other_qs = Testimonial.objects.filter(
                column=target_column,
                status=Testimonial.StatusChoices.APPROVED,
            )
            if self.instance is not None:
                other_qs = other_qs.exclude(pk=self.instance.pk)
            other_count = other_qs.count()
            max_allowed = other_count + 1

            requested_order = attrs.get('display_order')
            if requested_order is None:
                # Auto-place at end when approving a pending user submission or creating without explicit order
                if (
                    self.instance is None
                    or self.instance.status != Testimonial.StatusChoices.APPROVED
                    or self.instance.column != target_column
                ):
                    attrs['display_order'] = max_allowed
                else:
                    attrs['display_order'] = min(self.instance.display_order, max_allowed)
            elif requested_order > max_allowed:
                raise serializers.ValidationError({
                    'display_order': (
                        f'Latest order in Column {target_column} is #{other_count}. '
                        f'You can only choose between #1 and #{max_allowed} (no gaps allowed).'
                    )
                })

        return attrs

    def create(self, validated_data):
        validated_data.pop('remove_avatar', None)
        if validated_data.get('avatar_file'):
            validated_data['avatar_path'] = ''

        with transaction.atomic():
            desired_order = validated_data.get('display_order', 1)
            instance = super().create(validated_data)
            resequence_column(instance.column, instance, desired_order)
            instance.refresh_from_db()
            return instance

    def update(self, instance: Testimonial, validated_data):
        remove_avatar = validated_data.pop('remove_avatar', False)
        new_file = validated_data.get('avatar_file')
        old_column = instance.column

        if remove_avatar and not new_file:
            if instance.avatar_file:
                instance.avatar_file.delete(save=False)
            validated_data['avatar_file'] = None
            validated_data['avatar_path'] = ''
        elif new_file:
            if instance.avatar_file and instance.avatar_file != new_file:
                instance.avatar_file.delete(save=False)
            validated_data['avatar_path'] = ''

        with transaction.atomic():
            updated = super().update(instance, validated_data)
            desired_order = validated_data.get('display_order', updated.display_order)
            if updated.status == Testimonial.StatusChoices.APPROVED:
                resequence_column(updated.column, updated, desired_order)
            if old_column != updated.column or updated.status != Testimonial.StatusChoices.APPROVED:
                resequence_column(old_column)
            updated.refresh_from_db()
            return updated


class TestimonialPublicSerializer(serializers.ModelSerializer):
    """Read-only public serializer for approved live success story cards."""

    avatar = serializers.SerializerMethodField(read_only=True)
    initials = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Testimonial
        fields = [
            'id',
            'name',
            'role',
            'quote',
            'rating',
            'icon',
            'avatar',
            'initials',
            'country',
            'column',
            'display_order',
        ]

    def get_avatar(self, obj: Testimonial) -> str:
        return obj.resolved_avatar

    def get_initials(self, obj: Testimonial) -> str:
        return obj.resolved_initials


class PublicTestimonialSubmitSerializer(serializers.ModelSerializer):
    """Throttled public submission serializer forcing user source & pending moderation."""

    website = serializers.CharField(
        required=False, allow_blank=True, default='', write_only=True
    )
    name = serializers.CharField(min_length=2, max_length=60)
    role = serializers.CharField(
        max_length=80, required=False, allow_blank=True, default=''
    )
    quote = serializers.CharField(max_length=280)
    rating = serializers.IntegerField(min_value=1, max_value=5, default=5)
    country = serializers.ChoiceField(
        choices=[Testimonial.CountryChoices.UAE, Testimonial.CountryChoices.INDIA],
        required=False,
        default=Testimonial.CountryChoices.UAE,
    )

    class Meta:
        model = Testimonial
        fields = [
            'name',
            'role',
            'quote',
            'rating',
            'icon',
            'avatar_file',
            'country',
            'website',
        ]

    def validate_website(self, value: str) -> str:
        if (value or '').strip():
            raise serializers.ValidationError('Invalid submission detected.')
        return ''

    def validate_name(self, value: str) -> str:
        cleaned = ' '.join((value or '').split())
        if len(cleaned) < 2:
            raise serializers.ValidationError('Please enter your name.')
        return cleaned

    def validate_role(self, value: str) -> str:
        return ' '.join((value or '').split())

    def validate_quote(self, value: str) -> str:
        return clean_quote_value(value)

    def validate_rating(self, value: int) -> int:
        return clean_rating_value(value)

    def validate_avatar_file(self, value):
        return validate_avatar_upload(value, MAX_PUBLIC_AVATAR_BYTES)

    def create(self, validated_data):
        validated_data.pop('website', None)
        # Pick the column currently holding the fewest approved reviews as suggested target
        col_counts = {
            c: Testimonial.objects.filter(
                column=c, status=Testimonial.StatusChoices.APPROVED
            ).count()
            for c in VALID_COLUMNS
        }
        suggested_col = min(VALID_COLUMNS, key=lambda c: col_counts[c])
        return Testimonial.objects.create(
            **validated_data,
            column=suggested_col,
            source=Testimonial.SourceChoices.USER,
            status=Testimonial.StatusChoices.PENDING,
            is_active=True,
            display_order=col_counts[suggested_col] + 1,
        )
