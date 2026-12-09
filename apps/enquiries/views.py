"""API views for public submission and admin CRM management of Contact Enquiries & Service Proposals."""

from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import (
    ContactEnquiry,
    NewsletterSubscriber,
    ProposalAttachment,
    ServiceProposal,
)
from .serializers import (
    AdminContactEnquirySerializer,
    AdminNewsletterSubscriberSerializer,
    AdminServiceProposalSerializer,
    PublicContactEnquirySerializer,
    PublicNewsletterSubscribeSerializer,
    PublicServiceProposalSerializer,
    validate_proposal_files,
)


class PublicContactSubmitView(generics.CreateAPIView):
    """Public endpoint to submit a general contact enquiry."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicContactEnquirySerializer

    @extend_schema(
        tags=['Enquiries (Public)'],
        summary='Submit a general contact enquiry',
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            {
                'status': 'received',
                'reference_code': instance.reference_code,
                'message': 'Thank you for reaching out. Our UAE corporate consultant will contact you shortly.',
            },
            status=status.HTTP_201_CREATED,
        )


class PublicProposalSubmitView(generics.CreateAPIView):
    """Public endpoint to submit a service proposal request with optional document attachments."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicServiceProposalSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @extend_schema(
        tags=['Enquiries (Public)'],
        summary='Submit a service proposal request with optional attachments',
    )
    def post(self, request, *args, **kwargs):
        files = request.FILES.getlist('attachments')
        validate_proposal_files(files)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            proposal = serializer.save()
            for file_obj in files:
                ProposalAttachment.objects.create(
                    proposal=proposal,
                    file=file_obj,
                    original_name=file_obj.name or 'attachment',
                    content_type=getattr(file_obj, 'content_type', '') or '',
                    file_size=getattr(file_obj, 'size', 0) or 0,
                )

        service_label = proposal.service or 'service'
        return Response(
            {
                'status': 'received',
                'reference_code': proposal.reference_code,
                'attachmentsCount': len(files),
                'message': f'Thank you for your {service_label} consultation request. Our UAE specialist will review your requirements and reach out shortly.',
            },
            status=status.HTTP_201_CREATED,
        )


class AdminContactListView(generics.ListAPIView):
    """Admin endpoint to list and filter contact enquiries."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminContactEnquirySerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = [
        'reference_code',
        'full_name',
        'email',
        'phone',
        'country',
        'branch_name',
        'branch_slug',
        'service',
        'message',
    ]
    filterset_fields = ['status', 'priority', 'branch_slug']
    pagination_class = None

    def get_queryset(self):
        return ContactEnquiry.objects.all().order_by('-created_at', '-id')


class AdminContactDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to inspect, update status/notes, or delete a contact enquiry."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminContactEnquirySerializer
    queryset = ContactEnquiry.objects.all()


class AdminProposalListView(generics.ListAPIView):
    """Admin endpoint to list and filter service proposal requests."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminServiceProposalSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = [
        'reference_code',
        'full_name',
        'email',
        'phone',
        'nationality',
        'emirate',
        'service',
        'category',
        'message',
    ]
    filterset_fields = ['status', 'priority']
    pagination_class = None

    def get_queryset(self):
        return (
            ServiceProposal.objects.prefetch_related('attachments')
            .all()
            .order_by('-created_at', '-id')
        )


class AdminProposalDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to inspect, update status/notes, or delete a service proposal."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminServiceProposalSerializer
    queryset = ServiceProposal.objects.prefetch_related('attachments').all()


class PublicNewsletterSubscribeView(generics.CreateAPIView):
    """Public endpoint to subscribe to The Takhlees Business Briefing."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicNewsletterSubscribeSerializer

    @extend_schema(
        tags=['Enquiries (Public)'],
        summary='Subscribe to The Takhlees Business Briefing newsletter',
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        source = serializer.validated_data.get('source') or 'business-briefing'

        existing = NewsletterSubscriber.objects.filter(email=email).first()
        if existing:
            if existing.status != 'subscribed':
                existing.status = 'subscribed'
                existing.source = source
                existing.save(update_fields=['status', 'source', 'updated_at'])
                return Response(
                    {
                        'status': 'subscribed',
                        'email': existing.email,
                        'message': 'Welcome back! You are subscribed to The Takhlees Business Briefing.',
                    },
                    status=status.HTTP_201_CREATED,
                )
            return Response(
                {
                    'status': 'already_subscribed',
                    'email': existing.email,
                    'message': 'You are already subscribed to The Takhlees Business Briefing.',
                },
                status=status.HTTP_200_OK,
            )

        sub = NewsletterSubscriber.objects.create(email=email, source=source)
        return Response(
            {
                'status': 'subscribed',
                'email': sub.email,
                'message': 'You are subscribed to The Takhlees Business Briefing. Watch your inbox for curated UAE regulatory and business updates.',
            },
            status=status.HTTP_201_CREATED,
        )


class AdminNewsletterListView(generics.ListAPIView):
    """Admin endpoint to list and search Business Briefing subscribers."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminNewsletterSubscriberSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['email', 'source']
    filterset_fields = ['status']
    pagination_class = None

    def get_queryset(self):
        return NewsletterSubscriber.objects.all().order_by('-subscribed_at', '-id')


class AdminNewsletterDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to update subscription status or delete a subscriber."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminNewsletterSubscriberSerializer
    queryset = NewsletterSubscriber.objects.all()
