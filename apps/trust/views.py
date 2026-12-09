"""API views for public and admin Trust & Certificates."""

from django.db.models import Count, Prefetch, Q
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from apps.pages.models import PageContent, PageSection
from apps.pages.schemas import PAGE_SCHEMA_MAP, get_default_content, get_section_schema
from .models import TrustCategory, TrustDocument
from .serializers import TrustCategorySerializer, TrustDocumentSerializer


def _annotated_categories_queryset():
    return TrustCategory.objects.annotate(
        active_documents_count=Count(
            'documents',
            filter=Q(documents__is_active=True),
        )
    ).order_by('display_order', 'id')


def _is_trust_section_visible() -> bool:
    section = PageSection.objects.filter(
        page__slug='about',
        section_key='trust_recognition',
    ).first()
    if not section or not isinstance(section.content, dict):
        return True
    raw = section.content.get('show_section', True)
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        return raw.strip().lower() not in {'false', '0', 'no', 'off'}
    return bool(raw)


class PublicTrustListView(APIView):
    """Public endpoint returning active Trust & Recognition categories and documents."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=['Trust & Certificates (Public)'],
        summary='List active trust categories, certificates, and section visibility',
    )
    def get(self, request):
        show_section = _is_trust_section_visible()
        categories_qs = (
            TrustCategory.objects.filter(is_active=True)
            .prefetch_related(
                Prefetch(
                    'documents',
                    queryset=TrustDocument.objects.filter(is_active=True).order_by(
                        'display_order', 'id'
                    ),
                )
            )
            .order_by('display_order', 'id')
        )

        categories_payload = []
        for cat in categories_qs:
            docs = list(cat.documents.all())
            if not docs:
                continue
            categories_payload.append(
                {
                    'id': cat.id,
                    'slug': cat.slug,
                    'label': cat.label,
                    'display_order': cat.display_order,
                    'documents': TrustDocumentSerializer(
                        docs,
                        many=True,
                        context={'request': request},
                    ).data,
                }
            )

        return Response(
            {
                'show_section': show_section,
                'categories': categories_payload,
            }
        )


class AdminTrustCategoryListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create Trust & Recognition categories."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = TrustCategorySerializer
    pagination_class = None

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminTrustCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a Trust category."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = TrustCategorySerializer

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminTrustDocumentListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create Trust certificates/documents."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = TrustDocumentSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    pagination_class = None

    def get_queryset(self):
        qs = TrustDocument.objects.select_related('category').order_by(
            'display_order', 'id'
        )
        category_id = self.request.query_params.get('category')
        if category_id and category_id != 'all':
            qs = qs.filter(category_id=category_id)
        return qs


class AdminTrustDocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a Trust certificate/document."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = TrustDocumentSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    queryset = TrustDocument.objects.select_related('category').all()

    def perform_destroy(self, instance: TrustDocument):
        if instance.certificate_image:
            instance.certificate_image.delete(save=False)
        instance.delete()


class AdminTrustVisibilityView(APIView):
    """Admin endpoint to read or toggle Trust & Recognition section visibility on /ae/about."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['Trust & Certificates (Admin)'],
        summary='Get Trust & Recognition section visibility on /ae/about',
    )
    def get(self, request):
        return Response({'show_section': _is_trust_section_visible()})

    @extend_schema(
        tags=['Trust & Certificates (Admin)'],
        summary='Toggle Trust & Recognition section visibility on /ae/about',
    )
    def patch(self, request):
        raw = request.data.get('show_section', True)
        if isinstance(raw, bool):
            visible = raw
        elif isinstance(raw, str):
            visible = raw.strip().lower() not in {'false', '0', 'no', 'off'}
        else:
            visible = bool(raw)

        page_schema = PAGE_SCHEMA_MAP['about']
        section_schema = get_section_schema('about', 'trust_recognition')
        page_obj, _ = PageContent.objects.get_or_create(
            slug='about',
            defaults={
                'title': page_schema['title'],
                'route': page_schema['route'],
                'description': page_schema['description'],
                'display_order': page_schema['display_order'],
            },
        )
        section_obj, created = PageSection.objects.get_or_create(
            page=page_obj,
            section_key='trust_recognition',
            defaults={
                'title': section_schema['title'],
                'description': section_schema['description'],
                'display_order': section_schema['display_order'],
                'content': get_default_content(section_schema),
            },
        )
        content = dict(section_obj.content or {})
        if created and not content:
            content = get_default_content(section_schema)
        content['show_section'] = 'true' if visible else 'false'
        section_obj.content = content
        section_obj.save(update_fields=['content', 'updated_at'])

        return Response({'show_section': visible}, status=status.HTTP_200_OK)

