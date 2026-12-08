"""Tests for Takhlees Services categories, DB service counts, and admin endpoints."""

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.authentication import ACCESS_COOKIE_NAME
from apps.services.models import ServiceCategory, ServiceItem

User = get_user_model()


class ServicesCatalogAPITests(TestCase):
    """Verify all 16 seeded categories, DB-driven service counts, and security."""

    def setUp(self) -> None:
        call_command('seed_services')
        self.client = APIClient()

    def test_public_lists_all_sixteen_categories_with_live_db_counts(self) -> None:
        res = self.client.get('/api/v1/services/categories/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['count'], 16)
        categories = res.data['categories']
        self.assertEqual(len(categories), 16)
        self.assertEqual(
            categories[0]['name'],
            'Business Setup, Trade Licences & Corporate PRO Services',
        )
        self.assertEqual(categories[0]['published_services_count'], 4)
        self.assertEqual(
            categories[-1]['name'],
            'Digital Marketing, Branding & Web Services',
        )
        self.assertEqual(categories[-1]['published_services_count'], 7)

    def test_unpublishing_service_updates_db_count_and_category_detail(self) -> None:
        cat = ServiceCategory.objects.get(slug='business-setup')
        first_item = cat.services.first()
        self.assertIsNotNone(first_item)
        first_item.is_published = False
        first_item.save()

        list_res = self.client.get('/api/v1/services/categories/')
        bs_entry = next(
            c for c in list_res.data['categories'] if c['slug'] == 'business-setup'
        )
        self.assertEqual(bs_entry['published_services_count'], 3)

        detail_res = self.client.get('/api/v1/services/categories/business-setup/')
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(detail_res.data['services']), 3)

    def test_category_with_zero_published_services_returns_empty_list(self) -> None:
        cat = ServiceCategory.objects.get(slug='insurance-services')
        ServiceItem.objects.filter(category=cat).update(is_published=False)

        detail_res = self.client.get('/api/v1/services/categories/insurance-services/')
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_res.data['published_services_count'], 0)
        self.assertEqual(detail_res.data['services'], [])

    def test_admin_endpoints_require_authentication_and_validate_errors(self) -> None:
        unauth = self.client.get('/api/v1/services/admin/categories/')
        self.assertEqual(unauth.status_code, status.HTTP_401_UNAUTHORIZED)

        from rest_framework_simplejwt.tokens import RefreshToken

        admin = User.objects.create_superuser(
            username='servicesadmin',
            email='servicesadmin@takhleesbusiness.com',
            password='StrongPassword123!',
        )
        token = str(RefreshToken.for_user(admin).access_token)
        self.client.cookies[ACCESS_COOKIE_NAME] = token

        bad_post = self.client.post(
            '/api/v1/services/admin/categories/',
            data={'slug': 'bad-category'},  # missing required name
            format='json',
        )
        self.assertEqual(bad_post.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('errors', bad_post.data)
