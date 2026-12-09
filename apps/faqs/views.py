"""API views for public and admin FAQ management."""

from django.db.models import Count, Prefetch, Q
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.authentication import CookieOrHeaderJWTAuthentication
from .models import (
    MAX_HOME_CATEGORIES,
    MIN_FAQS_PER_ACTIVE_CATEGORY,
    FaqCategory,
    FaqItem,
)
from .serializers import FaqCategorySerializer, FaqItemSerializer


def _annotated_categories_queryset():
    return FaqCategory.objects.annotate(
        active_items_count=Count('items', filter=Q(items__is_active=True)),
        total_items_count=Count('items'),
    ).order_by('display_order', 'id')


class PublicFaqListView(APIView):
    """Public endpoint returning up to 5 active FAQ categories (with >= 6 active FAQs each)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=['FAQs (Public)'],
        summary='List active FAQ categories and items for the public Home page',
    )
    def get(self, request):
        categories_qs = (
            FaqCategory.objects.filter(is_active=True)
            .prefetch_related(
                Prefetch(
                    'items',
                    queryset=FaqItem.objects.filter(is_active=True).order_by('display_order', 'id'),
                )
            )
            .order_by('display_order', 'id')
        )

        categories_payload = []
        items_payload = []
        for cat in categories_qs:
            cat_items = list(cat.items.all())
            if len(cat_items) < MIN_FAQS_PER_ACTIVE_CATEGORY:
                continue
            categories_payload.append(
                {
                    'id': cat.slug,
                    'db_id': cat.id,
                    'label': cat.label,
                    'icon_key': cat.icon_key,
                    'display_order': cat.display_order,
                }
            )
            for item in cat_items:
                items_payload.append(
                    {
                        'id': str(item.id),
                        'category': cat.slug,
                        'question': item.question,
                        'answer': item.answer,
                        'display_order': item.display_order,
                    }
                )
            if len(categories_payload) >= MAX_HOME_CATEGORIES:
                break

        return Response(
            {
                'categories': categories_payload,
                'items': items_payload,
            }
        )


class AdminFaqCategoryListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list or create FAQ categories."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = FaqCategorySerializer
    pagination_class = None

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminFaqCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete an FAQ category."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = FaqCategorySerializer

    def get_queryset(self):
        return _annotated_categories_queryset()


class AdminFaqItemListCreateView(generics.ListCreateAPIView):
    """Admin endpoint to list (with optional category/search filters) or create FAQ items."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = FaqItemSerializer
    pagination_class = None

    def get_queryset(self):
        qs = FaqItem.objects.select_related('category').order_by(
            'category__display_order',
            'display_order',
            'id',
        )
        category_param = (self.request.query_params.get('category') or '').strip()
        if category_param and category_param != 'all':
            if category_param.isdigit():
                qs = qs.filter(category_id=int(category_param))
            else:
                qs = qs.filter(category__slug=category_param)

        search = (self.request.query_params.get('search') or '').strip()
        if search:
            qs = qs.filter(Q(question__icontains=search) | Q(answer__icontains=search))
        return qs


class AdminFaqItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin endpoint to retrieve, update, or delete an FAQ item (enforces min-6 active guard)."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = FaqItemSerializer
    queryset = FaqItem.objects.select_related('category').all()

    def destroy(self, request, *args, **kwargs):
        instance: FaqItem = self.get_object()
        if instance.is_active and instance.category.is_active:
            active_count = FaqItem.objects.filter(
                category=instance.category,
                is_active=True,
            ).count()
            if active_count <= MIN_FAQS_PER_ACTIVE_CATEGORY:
                return Response(
                    {
                        'errors': {
                            'detail': [
                                f'Each active category requires at least {MIN_FAQS_PER_ACTIVE_CATEGORY} '
                                'active FAQs. Add another FAQ before removing this one.'
                            ]
                        }
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
