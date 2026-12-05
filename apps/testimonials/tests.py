"""Tests for Takhlees Testimonials / Success Stories admin & public APIs."""

from io import BytesIO
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.authentication import ACCESS_COOKIE_NAME
from apps.testimonials.models import Testimonial

User = get_user_model()


def make_test_webp() -> SimpleUploadedFile:
    buf = BytesIO()
    img = Image.new('RGB', (64, 64), color=(20, 103, 54))
    img.save(buf, format='WEBP')
    buf.seek(0)
    return SimpleUploadedFile('avatar.webp', buf.read(), content_type='image/webp')


class TestimonialsAPITests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.admin_user = User.objects.create_user(
            username='admin@takhleesbusiness.com',
            email='admin@takhleesbusiness.com',
            is_staff=True,
            is_superuser=True,
            is_active=True,
        )
        token = str(RefreshToken.for_user(self.admin_user).access_token)
        self.auth_cookie = token

        self.story = Testimonial.objects.create(
            name='Khalid Al Mansoori',
            role='Managing Partner',
            quote='Takhlees handled our commercial trade license renewal cleanly in one visit.',
            rating=5,
            icon=Testimonial.IconChoices.BUILDING,
            country=Testimonial.CountryChoices.UAE,
            column=1,
            source=Testimonial.SourceChoices.ADMIN,
            status=Testimonial.StatusChoices.APPROVED,
            display_order=1,
            is_active=True,
        )

    def test_admin_endpoints_require_authentication(self) -> None:
        res = self.client.get('/api/v1/testimonials/admin/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_admin_crud_and_strict_sequential_column_ordering(self) -> None:
        self.client.cookies[ACCESS_COOKIE_NAME] = self.auth_cookie

        # Cannot skip order (#3 when Column 1 currently only has #1)
        skip_res = self.client.post(
            '/api/v1/testimonials/admin/',
            data={
                'name': 'Skipped Order',
                'quote': 'Trying to jump directly to order 3 when last order is 1.',
                'rating': 5,
                'icon': 'award',
                'country': 'UAE',
                'column': 1,
                'display_order': 3,
            },
            format='json',
        )
        self.assertEqual(skip_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('display_order', skip_res.data['errors'])

        # Insert cleanly at #2 in Column 1 with blank role and cropped avatar
        create_res = self.client.post(
            '/api/v1/testimonials/admin/',
            data={
                'name': 'Amina Al Zaabi',
                'role': '',
                'quote': 'Fast Emirates ID and Golden Visa processing with clear updates.',
                'rating': 4,
                'icon': 'award',
                'country': 'UAE',
                'column': 1,
                'source': 'admin',
                'status': 'approved',
                'display_order': 2,
                'avatar_file': make_test_webp(),
            },
            format='multipart',
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_res.data['role'], '')
        self.assertEqual(create_res.data['column'], 1)
        self.assertEqual(create_res.data['display_order'], 2)
        self.assertEqual(create_res.data['initials'], 'AZ')
        self.assertTrue(create_res.data['avatar'])

        story_id = create_res.data['id']

        # Reorder #2 -> #1 shifts Khalid to #2 cleanly
        move_res = self.client.patch(
            f'/api/v1/testimonials/admin/{story_id}/',
            data={'display_order': 1, 'remove_avatar': True, 'rating': 5},
            format='json',
        )
        self.assertEqual(move_res.status_code, status.HTTP_200_OK)
        self.assertEqual(move_res.data['display_order'], 1)
        self.assertEqual(move_res.data['avatar'], '')
        self.story.refresh_from_db()
        self.assertEqual(self.story.display_order, 2)

        # Delete #1 packs Khalid back to #1 cleanly
        del_res = self.client.delete(f'/api/v1/testimonials/admin/{story_id}/')
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.story.refresh_from_db()
        self.assertEqual(self.story.display_order, 1)

    def test_public_submit_lands_pending_and_summary_tracks_columns(self) -> None:
        submit_res = self.client.post(
            '/api/v1/testimonials/submit/',
            data={
                'name': 'Zayed Al Nahyan',
                'role': '',
                'quote': 'Smooth corporate PRO assistance and zero waiting time at the counter.',
                'rating': 5,
                'country': 'UAE',
            },
            format='json',
        )
        self.assertEqual(submit_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(submit_res.data['status'], 'pending')

        public_res = self.client.get('/api/v1/testimonials/?country=UAE')
        self.assertEqual(public_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(public_res.data), 1)

        self.client.cookies[ACCESS_COOKIE_NAME] = self.auth_cookie
        summary_res = self.client.get('/api/v1/testimonials/admin/summary/')
        self.assertEqual(summary_res.status_code, status.HTTP_200_OK)
        self.assertEqual(summary_res.data['column_counts']['1'], 1)
        self.assertEqual(summary_res.data['column_counts']['2'], 0)
        self.assertEqual(summary_res.data['user_pending_count'], 1)

        user_list = self.client.get('/api/v1/testimonials/admin/?source=user')
        user_id = user_list.data['results'][0]['id']
        approve_res = self.client.patch(
            f'/api/v1/testimonials/admin/{user_id}/',
            data={'status': 'approved', 'column': 2},
            format='json',
        )
        self.assertEqual(approve_res.status_code, status.HTTP_200_OK)
        self.assertEqual(approve_res.data['column'], 2)
        self.assertEqual(approve_res.data['display_order'], 1)

    def test_honeypot_blocks_bot_submission(self) -> None:
        res = self.client.post(
            '/api/v1/testimonials/submit/',
            data={
                'name': 'Bot User',
                'quote': 'Buy cheap spam links at fake website right now!',
                'rating': 5,
                'website': 'https://spam.example.com',
            },
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
