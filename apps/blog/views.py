"""API views for public and admin Takhlees Blog."""

import os
import uuid
from django.core.files.storage import default_storage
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
from .models import BlogCategory, BlogPost, publish_due_scheduled_posts
from .serializers import (
    ALLOWED_IMAGE_EXTENSIONS,
    ALLOWED_IMAGE_MIMES,
    MAX_IMAGE_BYTES,
    AdminBlogPostSerializer,
    BlogCategorySerializer,
    PublicBlogArticleSerializer,
)


def _annotated_categories_queryset():
    publish_due_scheduled_posts()
    return BlogCategory.objects.annotate(
        published_posts_count=Count(
            'posts',
            filter=Q(posts__is_published=True, posts__show_in_listing=True),
        )
    ).order_by('sequence_number', 'id')


class PublicBlogArticleListView(generics.ListAPIView):
    """Public endpoint returning published blog articles ordered newest-first."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicBlogArticleSerializer
    pagination_class = None

    def get_queryset(self):
        publish_due_scheduled_posts()
        qs = BlogPost.objects.select_related('category').filter(
            is_published=True
        )
        include_unlisted = self.request.query_params.get('include_unlisted')
        if include_unlisted not in ('1', 'true', 'True'):
            qs = qs.filter(show_in_listing=True)
        home_only = self.request.query_params.get('home')
        if home_only in ('1', 'true', 'True'):
            home_qs = qs.filter(show_on_home=True)
            if home_qs.exists():
                qs = home_qs
        qs = qs.order_by('-is_featured', '-published_at', 'sequence_number', '-id')
        if home_only in ('1', 'true', 'True'):
            return qs[:9]
        category_slug = self.request.query_params.get('category')
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        return qs

    @extend_schema(
        tags=['Blog (Public)'],
        summary='List published UAE corporate journal articles',
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PublicBlogArticleDetailView(generics.RetrieveAPIView):
    """Public endpoint returning full structured article by slug."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicBlogArticleSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        publish_due_scheduled_posts()
        return BlogPost.objects.select_related('category').filter(
            is_published=True
        )


class AdminBlogCategoryListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create blog categories."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = BlogCategorySerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['name', 'slug']
    filterset_fields = ['is_active']
    pagination_class = None

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminBlogCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a blog category."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = BlogCategorySerializer

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminBlogPostListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create structured blog articles."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminBlogPostSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['title', 'excerpt', 'slug', 'author_name', 'category__name']
    filterset_fields = ['category', 'is_published', 'is_featured']
    pagination_class = None

    def get_queryset(self):
        publish_due_scheduled_posts()
        return BlogPost.objects.select_related('category').order_by(
            '-published_at', 'sequence_number', '-id'
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_featured and instance.is_published:
            other_count = (
                BlogPost.objects.filter(is_featured=True, is_published=True)
                .exclude(pk=instance.pk)
                .count()
            )
            if other_count < 3:
                return Response(
                    {
                        'detail': 'Minimum 3 Featured Insights are required. Swap this article out before deleting.'
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return super().destroy(request, *args, **kwargs)


class AdminBlogSwapFeaturedView(APIView):
    """Atomically swap one Featured Insight article with another to maintain exact 3."""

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
            old_post = BlogPost.objects.select_for_update().filter(pk=replace_id).first()
            new_post = BlogPost.objects.select_for_update().filter(pk=with_id).first()
            if not old_post or not new_post:
                return Response(
                    {'detail': 'Blog article not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            old_post.is_featured = False
            old_post.save(update_fields=['is_featured', 'updated_at'])

            new_post.is_featured = True
            new_post.is_published = True
            new_post.save(update_fields=['is_featured', 'is_published', 'updated_at'])

        return Response({'swapped': True, 'replace_id': old_post.id, 'with_id': new_post.id})


class AdminBlogSwapHomeView(APIView):
    """Atomically swap one Home Page Journal article with another (max 9)."""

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
            old_post = BlogPost.objects.select_for_update().filter(pk=replace_id).first()
            new_post = BlogPost.objects.select_for_update().filter(pk=with_id).first()
            if not old_post or not new_post:
                return Response(
                    {'detail': 'Blog article not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            old_post.show_on_home = False
            old_post.save(update_fields=['show_on_home', 'updated_at'])

            new_post.show_on_home = True
            new_post.is_published = True
            new_post.show_in_listing = True
            new_post.save(
                update_fields=['show_on_home', 'is_published', 'show_in_listing', 'updated_at']
            )

        return Response({'swapped': True, 'replace_id': old_post.id, 'with_id': new_post.id})


class AdminBlogInlineImageUploadView(APIView):
    """Upload an inline content image for a blog article block and return its absolute URL."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        summary='Upload inline blog content image',
        description='Validates and stores an inline article image (JPG, PNG, WEBP, AVIF up to 10MB) and returns its URL.',
    )
    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('image')
        if not file_obj:
            return Response(
                {'detail': 'No image file provided.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ext = os.path.splitext(file_obj.name)[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            return Response(
                {'detail': 'Unsupported file type. Use JPG, PNG, WEBP, or AVIF.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        content_type = getattr(file_obj, 'content_type', '')
        if content_type and content_type not in ALLOWED_IMAGE_MIMES:
            return Response(
                {'detail': 'Invalid image MIME type.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if file_obj.size > MAX_IMAGE_BYTES:
            return Response(
                {'detail': 'Image size exceeds 10MB limit.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        filename = f'blog/inline/{uuid.uuid4().hex}{ext}'
        saved_path = default_storage.save(filename, file_obj)
        url = default_storage.url(saved_path)
        absolute_url = request.build_absolute_uri(url)
        return Response({'url': absolute_url}, status=status.HTTP_201_CREATED)


class AdminBlogPostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete a blog article."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AdminBlogPostSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        publish_due_scheduled_posts()
        return BlogPost.objects.select_related('category').order_by(
            '-published_at', 'sequence_number', '-id'
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_featured and instance.is_published:
            other_count = (
                BlogPost.objects.filter(is_featured=True, is_published=True)
                .exclude(pk=instance.pk)
                .count()
            )
            if other_count < 3:
                return Response(
                    {
                        'detail': 'Minimum 3 Featured Insights are required. Swap this article out before deleting.'
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return super().destroy(request, *args, **kwargs)


class AdminBlogSwapFeaturedView(APIView):
    """Atomically swap one Featured Insight article with another to maintain exact 3."""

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
            old_post = BlogPost.objects.select_for_update().filter(pk=replace_id).first()
            new_post = BlogPost.objects.select_for_update().filter(pk=with_id).first()
            if not old_post or not new_post:
                return Response(
                    {'detail': 'Blog article not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            old_post.is_featured = False
            old_post.save(update_fields=['is_featured', 'updated_at'])

            new_post.is_featured = True
            new_post.is_published = True
            new_post.save(update_fields=['is_featured', 'is_published', 'updated_at'])

        return Response({'swapped': True, 'replace_id': old_post.id, 'with_id': new_post.id})


class AdminBlogSwapHomeView(APIView):
    """Atomically swap one Home Page Journal article with another (max 9)."""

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
            old_post = BlogPost.objects.select_for_update().filter(pk=replace_id).first()
            new_post = BlogPost.objects.select_for_update().filter(pk=with_id).first()
            if not old_post or not new_post:
                return Response(
                    {'detail': 'Blog article not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            old_post.show_on_home = False
            old_post.save(update_fields=['show_on_home', 'updated_at'])

            new_post.show_on_home = True
            new_post.is_published = True
            new_post.show_in_listing = True
            new_post.save(
                update_fields=['show_on_home', 'is_published', 'show_in_listing', 'updated_at']
            )

        return Response({'swapped': True, 'replace_id': old_post.id, 'with_id': new_post.id})


class AdminBlogInlineImageUploadView(APIView):
    """Upload an inline content image for a blog article block and return its absolute URL."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        summary='Upload inline blog content image',
        description='Validates and stores an inline article image (JPG, PNG, WEBP, AVIF up to 10MB) and returns its URL.',
    )
    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('image')
        if not file_obj:
            return Response(
                {'detail': 'No image file provided.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ext = os.path.splitext(file_obj.name)[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            return Response(
                {'detail': 'Unsupported file type. Use JPG, PNG, WEBP, or AVIF.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        content_type = getattr(file_obj, 'content_type', '')
        if content_type and content_type not in ALLOWED_IMAGE_MIMES:
            return Response(
                {'detail': 'Invalid image MIME type.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if file_obj.size > MAX_IMAGE_BYTES:
            return Response(
                {'detail': 'Image size exceeds 10MB limit.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        filename = f'blog/inline/{uuid.uuid4().hex}{ext}'
        saved_path = default_storage.save(filename, file_obj)
        url = default_storage.url(saved_path)
        absolute_url = request.build_absolute_uri(url)
        return Response({'url': absolute_url}, status=status.HTTP_201_CREATED)
