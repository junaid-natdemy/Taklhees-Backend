"""API views for Takhlees Business career opportunities and applications."""

from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import JobApplication, JobOpening
from .serializers import (
    JobApplicationAdminSerializer,
    JobApplicationCreateSerializer,
    JobOpeningAdminSerializer,
    JobOpeningPublicSerializer,
)


class CareerApplicationThrottle(SimpleRateThrottle):
    """Limit public job application submissions per client IP to prevent abuse."""

    scope = 'career_application_submit'
    rate = '10/hour'

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        if not ident:
            return None
        return self.cache_format % {'scope': self.scope, 'ident': ident}


class PublicJobOpeningPagination(PageNumberPagination):
    """Paginate public job openings with filter facets metadata."""

    page_size = 6
    page_size_query_param = 'page_size'
    max_page_size = 50


class AdminJobOpeningPagination(PageNumberPagination):
    """Paginate admin job openings and applications."""

    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 200


class PublicJobOpeningListView(generics.ListAPIView):
    """Public endpoint returning active, published job openings with search, filters, sorting, and facets."""

    permission_classes = [AllowAny]
    serializer_class = JobOpeningPublicSerializer
    pagination_class = PublicJobOpeningPagination
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ['department', 'location', 'employment_type', 'is_featured', 'is_new']
    search_fields = ['title', 'department', 'location', 'summary', 'description']
    ordering_fields = ['published_at', 'display_order', 'is_featured', 'title']
    ordering = ['-is_featured', 'display_order', '-published_at', '-id']

    def get_queryset(self):
        return JobOpening.objects.filter(is_active=True, is_published=True)

    def _build_facets(self) -> dict:
        base_qs = self.get_queryset()
        departments = sorted(
            {
                d.strip()
                for d in base_qs.values_list('department', flat=True)
                if d and d.strip()
            }
        )
        locations = sorted(
            {
                loc.strip()
                for loc in base_qs.values_list('location', flat=True)
                if loc and loc.strip()
            }
        )
        raw_types = set(base_qs.values_list('employment_type', flat=True))
        label_map = dict(JobOpening.EmploymentTypeChoices.choices)
        employment_types = [
            {'value': val, 'label': label_map.get(val, val)}
            for val, _ in JobOpening.EmploymentTypeChoices.choices
            if val in raw_types
        ]
        return {
            'total_openings': base_qs.count(),
            'departments': departments,
            'locations': locations,
            'employment_types': employment_types,
        }

    @extend_schema(
        tags=['Careers (Public)'],
        summary='List published and active job openings',
    )
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        facets = self._build_facets()

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response = self.get_paginated_response(serializer.data)
            response.data['facets'] = facets
            return response

        serializer = self.get_serializer(queryset, many=True)
        return Response({'results': serializer.data, 'facets': facets})


class PublicJobOpeningDetailView(generics.RetrieveAPIView):
    """Public endpoint returning a single active and published job opening by slug."""

    permission_classes = [AllowAny]
    serializer_class = JobOpeningPublicSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return JobOpening.objects.filter(is_active=True, is_published=True)

    @extend_schema(
        tags=['Careers (Public)'],
        summary='Retrieve a single published job opening by slug',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PublicJobApplicationCreateView(generics.CreateAPIView):
    """Public endpoint for submitting a job application with CV upload."""

    permission_classes = [AllowAny]
    throttle_classes = [CareerApplicationThrottle]
    serializer_class = JobApplicationCreateSerializer
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        tags=['Careers (Public)'],
        summary='Submit a job application with CV upload',
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        application = serializer.save()
        return Response(
            {
                'id': application.id,
                'reference_code': application.reference_code,
                'job_id': application.job_id,
                'job_title': application.job_title_snapshot,
                'status': application.status,
                'created_at': application.created_at,
            },
            status=status.HTTP_201_CREATED,
        )


class AdminJobOpeningListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list, filter, search, and create job openings."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = JobOpeningAdminSerializer
    pagination_class = AdminJobOpeningPagination
    queryset = JobOpening.objects.all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ['department', 'location', 'employment_type', 'is_active', 'is_published', 'is_featured', 'is_new']
    search_fields = ['title', 'department', 'location', 'summary', 'description']
    ordering_fields = ['display_order', 'published_at', 'created_at', 'updated_at', 'title']
    ordering = ['-is_featured', 'display_order', '-published_at', '-id']

    @extend_schema(
        tags=['Careers (Admin)'],
        summary='List all job openings for admin management',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        tags=['Careers (Admin)'],
        summary='Create a new job opening',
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


class AdminJobOpeningDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a job opening."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = JobOpeningAdminSerializer
    queryset = JobOpening.objects.all()

    @extend_schema(tags=['Careers (Admin)'], summary='Retrieve job opening')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Careers (Admin)'], summary='Update job opening')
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

    @extend_schema(tags=['Careers (Admin)'], summary='Delete job opening')
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class AdminJobApplicationListView(generics.ListAPIView):
    """Admin endpoint to list and filter candidate applications."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = JobApplicationAdminSerializer
    pagination_class = AdminJobOpeningPagination
    queryset = JobApplication.objects.select_related('job').all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ['job', 'status']
    search_fields = ['reference_code', 'full_name', 'email', 'job_title_snapshot']
    ordering_fields = ['created_at', 'status']
    ordering = ['-created_at', '-id']

    @extend_schema(tags=['Careers (Admin)'], summary='List candidate applications')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class AdminJobApplicationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update status, or delete a candidate application."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = JobApplicationAdminSerializer
    queryset = JobApplication.objects.select_related('job').all()

    @extend_schema(tags=['Careers (Admin)'], summary='Retrieve candidate application')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Careers (Admin)'], summary='Update candidate application status')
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

    @extend_schema(tags=['Careers (Admin)'], summary='Delete candidate application')
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)
