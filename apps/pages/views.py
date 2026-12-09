"""API views for the 8-page Takhlees Business Content CMS."""

from __future__ import annotations

import json
from typing import Any

from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import HeroDriftCard, PageContent, PageSection, PageSectionMedia
from .schemas import (
    PAGE_SCHEMA_MAP,
    PAGE_SCHEMAS,
    get_default_content,
    get_section_schema,
    validate_crop_payload,
    validate_section_content,
)
from .serializers import (
    AdminHeroDriftCardSerializer,
    PublicHeroDriftCardSerializer,
    collect_dynamic_image_slots,
    serialize_admin_section,
    serialize_public_section,
    validate_uploaded_image,
)


def _get_or_init_page_records(page_slug: str) -> tuple[PageContent | None, dict[str, PageSection]]:
    page_obj = PageContent.objects.filter(slug=page_slug).first()
    if not page_obj:
        return None, {}
    sections = (
        PageSection.objects.filter(page=page_obj)
        .prefetch_related('media_slots')
        .order_by('display_order', 'id')
    )
    return page_obj, {s.section_key: s for s in sections}


def _media_map(section_obj: PageSection | None) -> dict[str, PageSectionMedia]:
    if not section_obj:
        return {}
    return {m.slot_key: m for m in section_obj.media_slots.all()}


class AdminPageListView(APIView):
    """Return the 8 managed page cards with section & image counts."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    @extend_schema(tags=['Pages CMS (Admin)'], summary='List the 8 managed CMS page cards')
    def get(self, request):
        db_pages = {p.slug: p for p in PageContent.objects.all()}
        cards: list[dict[str, Any]] = []
        for schema in PAGE_SCHEMAS:
            db_page = db_pages.get(schema['slug'])
            image_count = sum(len(s.get('images', [])) for s in schema['sections'])
            cards.append({
                'slug': schema['slug'],
                'title': schema['title'],
                'route': schema['route'],
                'description': schema['description'],
                'display_order': schema['display_order'],
                'section_count': len(schema['sections']),
                'editable_image_count': image_count,
                'updated_at': db_page.updated_at.isoformat() if db_page else None,
            })
        return Response({'pages': cards})


class AdminPageDetailView(APIView):
    """Return all ordered sections + schemas + current values for one page."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    @extend_schema(tags=['Pages CMS (Admin)'], summary='Get full section schemas and content for a page')
    def get(self, request, page_slug: str):
        page_schema = PAGE_SCHEMA_MAP.get(page_slug)
        if not page_schema:
            return Response({'errors': {'page': ['Unknown page slug.']}}, status=status.HTTP_404_NOT_FOUND)

        page_obj, section_map = _get_or_init_page_records(page_slug)
        sections_payload = [
            serialize_admin_section(
                sec_schema,
                section_map.get(sec_schema['section_key']),
                _media_map(section_map.get(sec_schema['section_key'])),
                request,
            )
            for sec_schema in page_schema['sections']
        ]
        return Response({
            'slug': page_schema['slug'],
            'title': page_schema['title'],
            'route': page_schema['route'],
            'description': page_schema['description'],
            'updated_at': page_obj.updated_at.isoformat() if page_obj else None,
            'sections': sections_payload,
        })


class AdminSectionUpdateView(APIView):
    """Validate and save one section's fixed-length copy + foreground cropped images."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @extend_schema(tags=['Pages CMS (Admin)'], summary='Update a page section content and foreground images')
    def patch(self, request, page_slug: str, section_key: str):
        page_schema = PAGE_SCHEMA_MAP.get(page_slug)
        section_schema = get_section_schema(page_slug, section_key)
        if not page_schema or not section_schema:
            return Response(
                {'errors': {'section': ['Unknown page or section key.']}},
                status=status.HTTP_404_NOT_FOUND,
            )

        raw_content = request.data.get('content', {})
        if isinstance(raw_content, str):
            try:
                raw_content = json.loads(raw_content)
            except json.JSONDecodeError:
                return Response(
                    {'errors': {'content': ['Invalid JSON in content field.']}},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        cleaned_content, errors = validate_section_content(page_slug, section_key, raw_content)

        # Validate foreground image uploads & crop payloads (static + inline-image repeater slots)
        dynamic_slots = collect_dynamic_image_slots(section_schema, cleaned_content)
        slot_map = {slot['key']: slot for slot in dynamic_slots}
        pending_media: dict[str, dict[str, Any]] = {}

        for slot_key, slot_schema in slot_map.items():
            uploaded_file = request.FILES.get(f'image__{slot_key}')
            raw_crop = request.data.get(f'crop__{slot_key}')
            raw_alt = request.data.get(f'alt__{slot_key}')
            reset_image = str(request.data.get(f'reset_image__{slot_key}', '')).lower() == 'true'

            if uploaded_file is not None:
                img_error = validate_uploaded_image(uploaded_file)
                if img_error:
                    errors[f'image__{slot_key}'] = [img_error]

            parsed_crop = None
            if raw_crop is not None:
                if isinstance(raw_crop, str):
                    try:
                        raw_crop = json.loads(raw_crop)
                    except json.JSONDecodeError:
                        errors[f'crop__{slot_key}'] = ['Invalid crop JSON.']
                        raw_crop = None
                if raw_crop is not None:
                    parsed_crop, crop_errors = validate_crop_payload(raw_crop)
                    errors.update(crop_errors)

            cleaned_alt = None
            if raw_alt is not None:
                cleaned_alt = str(raw_alt).strip()
                alt_max = slot_schema.get('alt_max_length', 140)
                if len(cleaned_alt) > alt_max:
                    errors[f'alt__{slot_key}'] = [f'Alt text must be at most {alt_max} characters.']

            if any([uploaded_file is not None, parsed_crop is not None, cleaned_alt is not None, reset_image]):
                pending_media[slot_key] = {
                    'file': uploaded_file,
                    'crop': parsed_crop,
                    'alt': cleaned_alt,
                    'reset': reset_image,
                }

        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            page_obj, _ = PageContent.objects.update_or_create(
                slug=page_slug,
                defaults={
                    'title': page_schema['title'],
                    'route': page_schema['route'],
                    'description': page_schema['description'],
                    'display_order': page_schema['display_order'],
                },
            )
            section_obj, _ = PageSection.objects.update_or_create(
                page=page_obj,
                section_key=section_key,
                defaults={
                    'title': section_schema['title'],
                    'description': section_schema['description'],
                    'display_order': section_schema['display_order'],
                    'content': cleaned_content,
                },
            )

            for slot_key, update_data in pending_media.items():
                media_obj, _ = PageSectionMedia.objects.get_or_create(
                    section=section_obj,
                    slot_key=slot_key,
                )
                if update_data['reset']:
                    if media_obj.image_file:
                        media_obj.image_file.delete(save=False)
                    media_obj.image_file = None
                    media_obj.crop = {'zoom': 1.0, 'focusX': 50, 'focusY': 50}
                    media_obj.alt_text = ''
                    media_obj.save()
                else:
                    if update_data['file'] is not None:
                        if media_obj.image_file:
                            media_obj.image_file.delete(save=False)
                        media_obj.image_file = update_data['file']
                    if update_data['crop'] is not None:
                        media_obj.crop = update_data['crop']
                    if update_data['alt'] is not None:
                        media_obj.alt_text = update_data['alt']
                    media_obj.save()

            page_obj.updated_at = timezone.now()
            page_obj.save(update_fields=['updated_at'])

        section_obj.refresh_from_db()
        return Response(
            serialize_admin_section(
                section_schema,
                section_obj,
                _media_map(section_obj),
                request,
            )
        )


class AdminSectionResetView(APIView):
    """Reset one section back to its seeded luxury defaults."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    @extend_schema(tags=['Pages CMS (Admin)'], summary='Reset a page section to factory defaults')
    def post(self, request, page_slug: str, section_key: str):
        page_schema = PAGE_SCHEMA_MAP.get(page_slug)
        section_schema = get_section_schema(page_slug, section_key)
        if not page_schema or not section_schema:
            return Response(
                {'errors': {'section': ['Unknown page or section key.']}},
                status=status.HTTP_404_NOT_FOUND,
            )

        defaults = get_default_content(section_schema)
        with transaction.atomic():
            page_obj, _ = PageContent.objects.update_or_create(
                slug=page_slug,
                defaults={
                    'title': page_schema['title'],
                    'route': page_schema['route'],
                    'description': page_schema['description'],
                    'display_order': page_schema['display_order'],
                },
            )
            section_obj, _ = PageSection.objects.update_or_create(
                page=page_obj,
                section_key=section_key,
                defaults={
                    'title': section_schema['title'],
                    'description': section_schema['description'],
                    'display_order': section_schema['display_order'],
                    'content': defaults,
                },
            )
            for media_obj in section_obj.media_slots.all():
                if media_obj.image_file:
                    media_obj.image_file.delete(save=False)
                media_obj.delete()

            page_obj.updated_at = timezone.now()
            page_obj.save(update_fields=['updated_at'])

        section_obj.refresh_from_db()
        return Response(
            serialize_admin_section(
                section_schema,
                section_obj,
                {},
                request,
            )
        )


class PublicPageDetailView(APIView):
    """Public endpoint serving merged section content & media for one of the 8 pages."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(tags=['Pages CMS (Public)'], summary='Fetch public CMS content for a page')
    def get(self, request, page_slug: str):
        page_schema = PAGE_SCHEMA_MAP.get(page_slug)
        if not page_schema:
            return Response({'errors': {'page': ['Unknown page slug.']}}, status=status.HTTP_404_NOT_FOUND)

        page_obj, section_map = _get_or_init_page_records(page_slug)
        sections_dict = {
            sec_schema['section_key']: serialize_public_section(
                sec_schema,
                section_map.get(sec_schema['section_key']),
                _media_map(section_map.get(sec_schema['section_key'])),
                request,
            )
            for sec_schema in page_schema['sections']
        }
        return Response({
            'slug': page_schema['slug'],
            'route': page_schema['route'],
            'updated_at': page_obj.updated_at.isoformat() if page_obj else None,
            'sections': sections_dict,
        })


class PublicDriftWallListView(generics.ListAPIView):
    """Public endpoint serving the 12 ordered Hero DriftWall cards for UAEHero."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicHeroDriftCardSerializer
    pagination_class = None

    def get_queryset(self):
        return HeroDriftCard.objects.filter(is_active=True).order_by(
            'column_index', 'sequence_number', 'id'
        )


class AdminDriftWallListView(generics.ListAPIView):
    """Admin endpoint listing all 12 Hero DriftWall cards grouped by column."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminHeroDriftCardSerializer
    pagination_class = None

    def get_queryset(self):
        return HeroDriftCard.objects.all().order_by(
            'column_index', 'sequence_number', 'id'
        )


class AdminDriftWallDetailView(generics.RetrieveUpdateAPIView):
    """Admin endpoint to update a Hero DriftWall card (image, title, caption, tone, target service)."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminHeroDriftCardSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    queryset = HeroDriftCard.objects.all()
