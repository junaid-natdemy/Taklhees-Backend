"""API views for public and admin Takhlees Gallery."""

from django.db import transaction
from django.db.models import Count, Q
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import GalleryCategory, GalleryItem
from .serializers import GalleryCategorySerializer, GalleryItemSerializer


def _annotated_categories_queryset():
    return GalleryCategory.objects.annotate(
        published_items_count=Count(
            'items',
            filter=Q(items__is_published=True),
        )
    ).order_by('sequence_number', 'id')


class PublicGalleryListView(generics.GenericAPIView):
    """Public endpoint returning active gallery categories and published photos."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = GalleryItemSerializer

    @extend_schema(
        tags=['Gallery (Public)'],
        summary='List active gallery categories and published exhibition photos',
    )
    def get(self, request, *args, **kwargs):
        categories_qs = _annotated_categories_queryset().filter(is_active=True)
        items_qs = (
            GalleryItem.objects.select_related('category')
            .filter(is_published=True)
            .order_by('sequence_number', 'id')
        )

        category_slug = request.query_params.get('category')
        if category_slug and category_slug != 'all':
            items_qs = items_qs.filter(category__slug=category_slug)

        categories_data = GalleryCategorySerializer(
            categories_qs,
            many=True,
            context={'request': request},
        ).data
        items_data = GalleryItemSerializer(
            items_qs,
            many=True,
            context={'request': request},
        ).data

        return Response(
            {
                'count': len(items_data),
                'categories': categories_data,
                'items': items_data,
            }
        )


class AdminGalleryCategoryListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create gallery categories."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = GalleryCategorySerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['title', 'slug', 'description']
    filterset_fields = ['is_active']
    pagination_class = None

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminGalleryCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a gallery category."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = GalleryCategorySerializer

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminGalleryItemListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create gallery photos (supports multipart upload)."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = GalleryItemSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['title', 'alt_text', 'slug', 'category__title']
    filterset_fields = ['category', 'is_published', 'is_featured']
    pagination_class = None

    def get_queryset(self):
        return GalleryItem.objects.select_related('category').order_by(
            'sequence_number', 'id'
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_featured and instance.is_published:
            other_count = (
                GalleryItem.objects.filter(is_featured=True, is_published=True)
                .exclude(pk=instance.pk)
                .count()
            )
            if other_count < 8:
                return Response(
                    {
                        'detail': 'Minimum 8 Hero Featured photos are required. Swap this photo out before deleting.'
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return super().destroy(request, *args, **kwargs)


class AdminGallerySwapFeaturedView(APIView):
    """Atomically swap one Hero Featured photo with another to keep exact 8."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    def post(self, request, *args, **kwargs):
        replace_id = request.data.get('replace_id')
        with_id = request.data.get('with_id')
        if not replace_id or not with_id:
            return Response(
                {'detail': 'Both replace_id and with_id are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            old_item = GalleryItem.objects.select_for_update().filter(pk=replace_id).first()
            new_item = GalleryItem.objects.select_for_update().filter(pk=with_id).first()
            if not old_item or not new_item:
                return Response(
                    {'detail': 'Gallery item not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            old_item.is_featured = False
            old_item.save(update_fields=['is_featured', 'updated_at'])

            new_item.is_featured = True
            new_item.is_published = True
            new_item.save(update_fields=['is_featured', 'is_published', 'updated_at'])

        return Response({'swapped': True, 'replace_id': old_item.id, 'with_id': new_item.id})


class AdminGalleryItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a gallery photo."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = GalleryItemSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return GalleryItem.objects.select_related('category').order_by(
            'sequence_number', 'id'
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_featured and instance.is_published:
            other_count = (
                GalleryItem.objects.filter(is_featured=True, is_published=True)
                .exclude(pk=instance.pk)
                .count()
            )
            if other_count < 8:
                return Response(
                    {
                        'detail': 'Minimum 8 Hero Featured photos are required. Swap this photo out before deleting.'
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return super().destroy(request, *args, **kwargs)


class AdminGallerySwapFeaturedView(APIView):
    """Atomically swap one Hero Featured photo with another to keep exact 8."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    def post(self, request, *args, **kwargs):
        replace_id = request.data.get('replace_id')
        with_id = request.data.get('with_id')
        if not replace_id or not with_id:
            return Response(
                {'detail': 'Both replace_id and with_id are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            old_item = GalleryItem.objects.select_for_update().filter(pk=replace_id).first()
            new_item = GalleryItem.objects.select_for_update().filter(pk=with_id).first()
            if not old_item or not new_item:
                return Response(
                    {'detail': 'Gallery item not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            old_item.is_featured = False
            old_item.save(update_fields=['is_featured', 'updated_at'])

            new_item.is_featured = True
            new_item.is_published = True
            new_item.save(update_fields=['is_featured', 'is_published', 'updated_at'])

        return Response({'swapped': True, 'replace_id': old_item.id, 'with_id': new_item.id})
