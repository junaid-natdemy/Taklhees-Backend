"""DRF serializers for Takhlees Business service categories and services."""

import json
from rest_framework import serializers
from .models import ServiceCategory, ServiceItem


class ServiceItemSerializer(serializers.ModelSerializer):
    """Serializer for individual service groups under a category."""

    category_slug = serializers.CharField(source='category.slug', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_icon = serializers.CharField(source='category.icon_name', read_only=True)
    deliverables = serializers.ListField(
        child=serializers.CharField(max_length=180),
        required=False,
        default=list,
    )
    required_documents = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=list,
    )
    eligibility_criteria = serializers.ListField(
        child=serializers.CharField(max_length=240),
        required=False,
        default=list,
    )
    process_steps = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=list,
    )

    class Meta:
        model = ServiceItem
        fields = [
            'id',
            'category',
            'sequence_number',
            'slug',
            'title',
            'authority',
            'summary',
            'deliverables',
            'required_documents',
            'eligibility_criteria',
            'process_steps',
            'image',
            'is_featured',
            'is_published',
            'category_slug',
            'category_name',
            'category_icon',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'category_slug',
            'category_name',
            'category_icon',
            'created_at',
            'updated_at',
        ]
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
            'image': {'required': False, 'allow_null': True},
        }

    def to_internal_value(self, data):
        # Support JSON-encoded list fields when submitted via multipart/form-data (image upload)
        mutable = data.dict() if hasattr(data, 'dict') else dict(data)
        for field_name in (
            'deliverables',
            'required_documents',
            'eligibility_criteria',
            'process_steps',
        ):
            raw = mutable.get(field_name)
            if isinstance(raw, str):
                try:
                    mutable[field_name] = json.loads(raw)
                except (ValueError, TypeError):
                    pass
        return super().to_internal_value(mutable)

    def validate_required_documents(self, value):
        cleaned = []
        for item in value or []:
            if not isinstance(item, dict):
                continue
            name = str(item.get('name', '')).strip()
            if not name:
                continue
            cleaned.append({
                'name': name[:180],
                'mandatory': bool(item.get('mandatory', True)),
                'note': str(item.get('note', '')).strip()[:240],
            })
        return cleaned

    def validate_process_steps(self, value):
        cleaned = []
        for item in value or []:
            if not isinstance(item, dict):
                continue
            title = str(item.get('title', '')).strip()
            if not title:
                continue
            cleaned.append({
                'title': title[:160],
                'description': str(item.get('description', '')).strip()[:320],
            })
        return cleaned

    def validate(self, attrs):
        next_featured = attrs.get(
            'is_featured',
            self.instance.is_featured if self.instance else False,
        )
        next_published = attrs.get(
            'is_published',
            self.instance.is_published if self.instance else True,
        )
        was_featured = bool(
            self.instance
            and self.instance.is_featured
            and self.instance.is_published
        )
        will_be_featured = bool(next_featured and next_published)

        if not was_featured and will_be_featured:
            other_count = (
                ServiceItem.objects.filter(is_featured=True, is_published=True)
                .exclude(pk=self.instance.pk if self.instance else None)
                .count()
            )
            if other_count >= 4:
                raise serializers.ValidationError(
                    {
                        'is_featured': [
                            'Maximum 4 services can be shown on the Home Page. Swap with an existing featured service.'
                        ]
                    }
                )
        return attrs


class ServiceCategoryListSerializer(serializers.ModelSerializer):
    """Serializer for listing service categories with live published service counts."""

    published_services_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = ServiceCategory
        fields = [
            'id',
            'sequence_number',
            'slug',
            'name',
            'short_tab_label',
            'description',
            'icon_name',
            'landmark_motif',
            'search_keywords',
            'published_services_count',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'published_services_count', 'created_at', 'updated_at']
        extra_kwargs = {
            'slug': {'required': False, 'allow_blank': True},
        }


class PublicServiceCategoryDetailSerializer(ServiceCategoryListSerializer):
    """Serializer for public category detail view containing published associated services."""

    services = serializers.SerializerMethodField()

    class Meta(ServiceCategoryListSerializer.Meta):
        fields = ServiceCategoryListSerializer.Meta.fields + ['services']

    def get_services(self, obj: ServiceCategory):
        # Reads prefetched published services when available to prevent N+1 queries.
        prefetched = getattr(obj, 'published_services_list', None)
        if prefetched is not None:
            return ServiceItemSerializer(prefetched, many=True, context=self.context).data
        qs = obj.services.filter(is_published=True).order_by('sequence_number', 'id')
        return ServiceItemSerializer(qs, many=True, context=self.context).data
