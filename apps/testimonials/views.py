"""API views for Takhlees Business testimonials & success stories."""

from django.db.models import Count, Q
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import Testimonial
from .serializers import (
    PublicTestimonialSubmitSerializer,
    TestimonialAdminSerializer,
    TestimonialPublicSerializer,
    resequence_column,
)


class TestimonialSubmissionThrottle(SimpleRateThrottle):
    """Limit public user testimonial submissions per client IP to prevent spam."""

    scope = 'testimonial_submit'
    rate = '5/hour'

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        if not ident:
            return None
        return self.cache_format % {'scope': self.scope, 'ident': ident}


class AdminTestimonialPagination(PageNumberPagination):
    page_size = 100
    page_size_query_param = 'page_size'
    max_page_size = 200


class AdminTestimonialListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list, filter by source/status, search, and create success stories."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = TestimonialAdminSerializer
    pagination_class = AdminTestimonialPagination
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    queryset = Testimonial.objects.all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ['column', 'source', 'status', 'country', 'is_active']
    search_fields = ['name', 'role', 'quote']
    ordering_fields = ['column', 'display_order', 'rating', 'created_at', 'updated_at']
    ordering = ['column', 'display_order', '-created_at', 'id']

    @extend_schema(
        tags=['Testimonials (Admin)'],
        summary='List all success stories for admin moderation and management',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        tags=['Testimonials (Admin)'],
        summary='Create a new admin-authored success story',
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


class AdminTestimonialDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, moderate/update, or delete a success story."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = TestimonialAdminSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    queryset = Testimonial.objects.all()

    @extend_schema(tags=['Testimonials (Admin)'], summary='Retrieve success story')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(tags=['Testimonials (Admin)'], summary='Update or moderate success story')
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

    @extend_schema(tags=['Testimonials (Admin)'], summary='Delete success story')
    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        col = instance.column
        response = super().delete(request, *args, **kwargs)
        resequence_column(col)
        return response


class AdminTestimonialSummaryView(APIView):
    """Admin endpoint returning counts by source, status, and latest per-column order."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['Testimonials (Admin)'],
        summary='Retrieve success story counts by source, moderation status, and column order',
    )
    def get(self, request):
        agg = Testimonial.objects.aggregate(
            total=Count('id'),
            admin_count=Count('id', filter=Q(source=Testimonial.SourceChoices.ADMIN)),
            user_count=Count('id', filter=Q(source=Testimonial.SourceChoices.USER)),
            pending_count=Count(
                'id', filter=Q(status=Testimonial.StatusChoices.PENDING)
            ),
            user_pending_count=Count(
                'id',
                filter=Q(
                    source=Testimonial.SourceChoices.USER,
                    status=Testimonial.StatusChoices.PENDING,
                ),
            ),
            approved_count=Count(
                'id',
                filter=Q(
                    status=Testimonial.StatusChoices.APPROVED,
                    is_active=True,
                ),
            ),
            col_1_last=Count(
                'id',
                filter=Q(column=1, status=Testimonial.StatusChoices.APPROVED),
            ),
            col_2_last=Count(
                'id',
                filter=Q(column=2, status=Testimonial.StatusChoices.APPROVED),
            ),
            col_3_last=Count(
                'id',
                filter=Q(column=3, status=Testimonial.StatusChoices.APPROVED),
            ),
        )
        return Response({
            'total': agg['total'],
            'admin_count': agg['admin_count'],
            'user_count': agg['user_count'],
            'pending_count': agg['pending_count'],
            'user_pending_count': agg['user_pending_count'],
            'approved_count': agg['approved_count'],
            'column_counts': {
                '1': agg['col_1_last'],
                '2': agg['col_2_last'],
                '3': agg['col_3_last'],
            },
        })


class PublicTestimonialListView(generics.ListAPIView):
    """Public endpoint returning active & approved client stories in display order."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = TestimonialPublicSerializer
    pagination_class = None

    def get_queryset(self):
        qs = Testimonial.objects.filter(
            is_active=True,
            status=Testimonial.StatusChoices.APPROVED,
        ).order_by('column', 'display_order', 'id')
        country = self.request.query_params.get('country')
        if country in (
            Testimonial.CountryChoices.UAE,
            Testimonial.CountryChoices.INDIA,
        ):
            qs = qs.filter(
                Q(country=country) | Q(country=Testimonial.CountryChoices.BOTH)
            )
        return qs

    @extend_schema(
        tags=['Testimonials (Public)'],
        summary='List approved public success stories',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PublicTestimonialSubmitView(APIView):
    """Public endpoint allowing website visitors to submit reviews for admin approval."""

    permission_classes = [AllowAny]
    authentication_classes = []
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    throttle_classes = [TestimonialSubmissionThrottle]

    @extend_schema(
        tags=['Testimonials (Public)'],
        summary='Submit a new client review (stored as pending admin verification)',
        request=PublicTestimonialSubmitSerializer,
    )
    def post(self, request):
        serializer = PublicTestimonialSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        testimonial = serializer.save()
        return Response(
            {
                'id': testimonial.id,
                'status': testimonial.status,
                'message': 'Thank you! Your review has been submitted for verification.',
            },
            status=status.HTTP_201_CREATED,
        )
