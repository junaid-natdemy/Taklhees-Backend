"""API views for public and admin Takhlees service categories and service items."""

from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import ServiceCategory, ServiceItem
from .serializers import (
    PublicServiceCategoryDetailSerializer,
    ServiceCategoryListSerializer,
    ServiceItemSerializer,
)


def _annotated_categories_queryset():
    return ServiceCategory.objects.annotate(
        published_services_count=Count(
            'services',
            filter=Q(services__is_published=True),
        )
    ).order_by('sequence_number', 'id')


class PublicFeaturedServiceListView(generics.ListAPIView):
    """Public endpoint returning up to 4 featured UAE services for the Home Page."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = ServiceItemSerializer
    pagination_class = None

    def get_queryset(self):
        return (
            ServiceItem.objects.select_related('category')
            .filter(is_published=True, is_featured=True, category__is_active=True)
            .order_by('sequence_number', 'id')[:4]
        )

    @extend_schema(
        tags=['Services (Public)'],
        summary='List up to 4 featured services shown on the UAE Home Page',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class AdminServiceSwapFeaturedView(APIView):
    """Atomically swap one Home Page featured service with another (max 4)."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['Services (Admin)'],
        summary='Swap a Home Page featured service (max 4)',
    )
    def post(self, request):
        replace_id = request.data.get('replace_id')
        with_id = request.data.get('with_id')
        if not replace_id or not with_id:
            return Response(
                {'detail': 'Both replace_id and with_id are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            old_item = ServiceItem.objects.select_for_update().filter(pk=replace_id).first()
            new_item = ServiceItem.objects.select_for_update().filter(pk=with_id).first()
            if not old_item or not new_item:
                return Response(
                    {'detail': 'Service item not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            old_item.is_featured = False
            old_item.save(update_fields=['is_featured', 'updated_at'])

            new_item.is_featured = True
            new_item.is_published = True
            new_item.save(update_fields=['is_featured', 'is_published', 'updated_at'])

        return Response(
            {'swapped': True, 'replace_id': old_item.id, 'with_id': new_item.id}
        )


class PublicServiceCategoryListView(generics.ListAPIView):
    """Public endpoint returning active service categories ordered with DB service counts."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = ServiceCategoryListSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'short_tab_label', 'description', 'search_keywords']
    pagination_class = None

    def get_queryset(self):
        return _annotated_categories_queryset().filter(is_active=True)

    @extend_schema(
        tags=['Services (Public)'],
        summary='List active UAE service categories with live published service counts',
    )
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(
            {
                'count': len(serializer.data),
                'categories': serializer.data,
            }
        )


class PublicServiceCategoryDetailView(generics.RetrieveAPIView):
    """Public endpoint returning a single category by slug and all its published services."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicServiceCategoryDetailSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        published_qs = ServiceItem.objects.filter(is_published=True).order_by(
            'sequence_number', 'id'
        )
        return _annotated_categories_queryset().filter(is_active=True).prefetch_related(
            Prefetch('services', queryset=published_qs, to_attr='published_services_list')
        )

    def get_object(self):
        return get_object_or_404(self.get_queryset(), slug=self.kwargs['slug'])

    @extend_schema(
        tags=['Services (Public)'],
        summary='Retrieve a service category and all its published associated services',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class AdminServiceCategoryListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create service categories."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = ServiceCategoryListSerializer
    queryset = _annotated_categories_queryset()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'slug', 'description', 'search_keywords']
    ordering_fields = ['sequence_number', 'name', 'created_at', 'updated_at']
    ordering = ['sequence_number', 'id']

    @extend_schema(tags=['Services (Admin)'], summary='List all service categories')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Services (Admin)'], summary='Create a new service category')
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AdminServiceCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a service category."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = ServiceCategoryListSerializer
    queryset = _annotated_categories_queryset()

    def _validated_update(self, request, *, partial: bool):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        self.perform_update(serializer)
        return Response(serializer.data)

    @extend_schema(tags=['Services (Admin)'], summary='Get service category')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Services (Admin)'], summary='Update service category')
    def put(self, request, *args, **kwargs):
        return self._validated_update(request, partial=False)

    @extend_schema(tags=['Services (Admin)'], summary='Partially update service category')
    def patch(self, request, *args, **kwargs):
        return self._validated_update(request, partial=True)

    @extend_schema(tags=['Services (Admin)'], summary='Delete service category')
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class AdminServiceItemListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create service items within a category."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    serializer_class = ServiceItemSerializer
    queryset = ServiceItem.objects.select_related('category').order_by(
        'category__sequence_number', 'sequence_number', 'id'
    )
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_published']
    search_fields = ['title', 'authority', 'summary', 'slug']
    ordering_fields = ['sequence_number', 'title', 'created_at', 'updated_at']

    @extend_schema(tags=['Services (Admin)'], summary='List all service items')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Services (Admin)'], summary='Create a new service item')
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AdminServiceItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete an individual service item."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    serializer_class = ServiceItemSerializer
    queryset = ServiceItem.objects.select_related('category').all()

    def _validated_update(self, request, *, partial: bool):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        self.perform_update(serializer)
        return Response(serializer.data)

    @extend_schema(tags=['Services (Admin)'], summary='Get service item')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Services (Admin)'], summary='Update service item')
    def put(self, request, *args, **kwargs):
        return self._validated_update(request, partial=False)

    @extend_schema(tags=['Services (Admin)'], summary='Partially update service item')
    def patch(self, request, *args, **kwargs):
        return self._validated_update(request, partial=True)

    @extend_schema(tags=['Services (Admin)'], summary='Delete service item')
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)
