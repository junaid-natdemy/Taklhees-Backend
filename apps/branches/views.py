"""API views for managing and serving Takhlees Business branches."""

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import Branch
from .serializers import BranchSerializer


class AdminBranchListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list, filter, search, and create branches."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = BranchSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    queryset = Branch.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['country', 'is_featured', 'is_active']
    search_fields = ['name', 'slug', 'location_label', 'address', 'phone', 'email']
    ordering_fields = ['sequence_number', 'name', 'created_at', 'updated_at']
    ordering = ['sequence_number', 'id']

    @extend_schema(
        tags=['Branches (Admin)'],
        summary='List all branches for admin management',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        tags=['Branches (Admin)'],
        summary='Create a new branch',
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class AdminBranchDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a specific branch."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = BranchSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    queryset = Branch.objects.all()

    @extend_schema(tags=['Branches (Admin)'], summary='Retrieve branch details')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Branches (Admin)'], summary='Update branch fields')
    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        self.perform_update(serializer)
        return Response(serializer.data)

    @extend_schema(tags=['Branches (Admin)'], summary='Delete a branch')
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class PublicBranchListView(generics.ListAPIView):
    """Public endpoint returning active Takhlees branches in sequence order."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = BranchSerializer
    pagination_class = None

    def get_queryset(self):
        qs = Branch.objects.filter(is_active=True).order_by('sequence_number', 'id')
        country = self.request.query_params.get('country')
        if country in (Branch.CountryChoices.UAE, Branch.CountryChoices.INDIA):
            qs = qs.filter(Q(country=country) | Q(country=Branch.CountryChoices.BOTH))
        return qs

    @extend_schema(tags=['Branches (Public)'], summary='List active branches')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PublicBranchDetailView(generics.RetrieveAPIView):
    """Public endpoint returning a single active branch by slug or id."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = BranchSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return Branch.objects.filter(is_active=True)

    def get_object(self):
        lookup = self.kwargs.get(self.lookup_field, '')
        qs = self.get_queryset()
        if lookup.isdigit():
            return get_object_or_404(qs, Q(slug=lookup) | Q(pk=int(lookup)))
        return get_object_or_404(qs, slug=lookup)

    @extend_schema(tags=['Branches (Public)'], summary='Retrieve active branch by slug or id')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
