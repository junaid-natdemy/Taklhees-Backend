"""Serializers and payload builders for Takhlees Business Page Content CMS."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from django.core.files.uploadedfile import UploadedFile
from rest_framework import serializers

from .models import PageContent, PageSection, PageSectionMedia
from .schemas import get_default_content

ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp', 'avif'}
ALLOWED_IMAGE_MIME_TYPES = {
    'image/jpeg',
    'image/png',
    'image/webp',
    'image/avif',
}


def validate_uploaded_image(file_obj: UploadedFile) -> str | None:
    """Validate extension and MIME type for uploaded foreground section images."""
    name = (file_obj.name or '').lower()
    ext = name.rsplit('.', 1)[-1] if '.' in name else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return 'Unsupported image format. Allowed: JPG, PNG, WEBP, AVIF.'
    content_type = (getattr(file_obj, 'content_type', '') or '').lower()
    if content_type and content_type not in ALLOWED_IMAGE_MIME_TYPES:
        return 'Invalid image MIME type.'
    if file_obj.size > 8 * 1024 * 1024:
        return 'Image file size must be 8 MB or smaller.'
    return None


DEFAULT_INLINE_MEDIA_SRCS: dict[str, tuple[str, str]] = {
    'impact_1': ('/images/impact/branches.webp', 'Luxury UAE emerald-glass corporate skyscraper towers'),
    'impact_2': ('/images/impact/staff.webp', 'Takhlees Emirati and international business advisory team in office'),
    'impact_3': ('/images/impact/collaborations.webp', 'Executive corporate partnership handshake overlooking Dubai skyline'),
    'impact_4': ('/images/impact/visas.webp', 'Embossed forest-green executive documentation portfolio and brass pen'),
    'impact_5': ('/images/impact/customers.webp', 'Satisfied business clients at Takhlees advisory desk'),
    'chapter_1': ('/images/about/journey-2010-beginning.webp', 'Traditional UAE sandstone archway overlooking early morning Dubai skyline'),
    'chapter_2': ('/images/about/journey-2015-growth.webp', 'Developing Dubai commercial financial district in natural daylight'),
    'chapter_3': ('/images/about/journey-2020-reach.webp', 'Expansive Downtown Dubai skyline along the waterfront canal'),
    'chapter_4': ('/images/about/journey-today-partner.webp', 'Executive business consultation inside a sunlit Dubai office'),
}


def collect_dynamic_image_slots(
    section_schema: dict[str, Any],
    content: dict[str, Any],
) -> list[dict[str, Any]]:
    """Combine static foreground image slots with inline-image repeater card keys."""
    slots = list(section_schema.get('images', []))
    for field in section_schema.get('fields', []):
        if field.get('type') != 'repeater' or not field.get('inline_image'):
            continue
        items = content.get(field['key'], field.get('default', []))
        if not isinstance(items, list):
            continue
        fallback_src = field.get('default_image_src', '')
        for item in items:
            if not isinstance(item, dict):
                continue
            media_key = str(item.get('media_key', '')).strip()
            if not media_key:
                continue
            src, alt = DEFAULT_INLINE_MEDIA_SRCS.get(
                media_key,
                (fallback_src, str(item.get('label', 'Section feature photo'))),
            )
            slots.append({
                'key': media_key,
                'label': str(item.get('label', media_key)),
                'aspect_ratio': field.get('aspect_ratio', '16/10'),
                'default_src': src,
                'default_alt': alt,
                'alt_max_length': 140,
                'default_crop': {'zoom': 1.0, 'focusX': 50, 'focusY': 50},
            })
    return slots


def serialize_section_media(
    section_schema: dict[str, Any],
    media_records: dict[str, PageSectionMedia],
    request: Any = None,
    content: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    """Resolve every foreground image slot with uploaded media or default fallback."""
    resolved: dict[str, dict[str, Any]] = {}
    slots = collect_dynamic_image_slots(section_schema, content or {})
    for slot in slots:
        slot_key = slot['key']
        record = media_records.get(slot_key)
        url = slot['default_src']
        alt = slot['default_alt']
        crop = deepcopy(slot['default_crop'])

        if record:
            if record.image_file:
                raw_url = record.image_file.url
                url = request.build_absolute_uri(raw_url) if request else raw_url
            if record.alt_text:
                alt = record.alt_text
            if isinstance(record.crop, dict) and record.crop:
                crop = {
                    'zoom': float(record.crop.get('zoom', 1.0)),
                    'focusX': float(record.crop.get('focusX', 50)),
                    'focusY': float(record.crop.get('focusY', 50)),
                }

        resolved[slot_key] = {
            'url': url,
            'alt': alt,
            'zoom': crop['zoom'],
            'focusX': crop['focusX'],
            'focusY': crop['focusY'],
            'is_custom': bool(record and record.image_file),
        }
    return resolved


def serialize_admin_section(
    section_schema: dict[str, Any],
    section_obj: PageSection | None,
    media_records: dict[str, PageSectionMedia],
    request: Any = None,
) -> dict[str, Any]:
    """Build complete admin section payload including schema, defaults, and live values."""
    defaults = get_default_content(section_schema)
    current = deepcopy(defaults)
    if section_obj and isinstance(section_obj.content, dict):
        for key, value in section_obj.content.items():
            if key in current:
                current[key] = value

    return {
        'section_key': section_schema['section_key'],
        'title': section_schema['title'],
        'description': section_schema['description'],
        'display_order': section_schema['display_order'],
        'fields': section_schema['fields'],
        'image_slots': section_schema.get('images', []),
        'content': current,
        'defaults': defaults,
        'media': serialize_section_media(section_schema, media_records, request, current),
        'updated_at': section_obj.updated_at.isoformat() if section_obj else None,
    }


def serialize_public_section(
    section_schema: dict[str, Any],
    section_obj: PageSection | None,
    media_records: dict[str, PageSectionMedia],
    request: Any = None,
) -> dict[str, Any]:
    """Build lightweight public payload for Next.js SSR/ISR pages."""
    defaults = get_default_content(section_schema)
    current = deepcopy(defaults)
    if section_obj and isinstance(section_obj.content, dict):
        for key, value in section_obj.content.items():
            if key in current:
                current[key] = value

    return {
        'content': current,
        'media': serialize_section_media(section_schema, media_records, request, current),
        'updated_at': section_obj.updated_at.isoformat() if section_obj else None,
    }


class PageSummarySerializer(serializers.ModelSerializer):
    """Serializer for the 8 page cards summary list in /admin/content."""

    section_count = serializers.IntegerField(read_only=True)
    editable_image_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = PageContent
        fields = [
            'slug',
            'title',
            'route',
            'description',
            'display_order',
            'section_count',
            'editable_image_count',
            'updated_at',
        ]
