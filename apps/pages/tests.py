"""Tests for the 8-page Takhlees Business Content CMS API."""

import json
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


def _make_test_webp() -> SimpleUploadedFile:
    buf = BytesIO()
    Image.new('RGB', (120, 80), color=(20, 103, 54)).save(buf, format='WEBP')
    return SimpleUploadedFile('test-slot.webp', buf.getvalue(), content_type='image/webp')


class PageContentCMSTests(TestCase):
    """Verify public & admin Page Content CMS endpoints and strict fixed-length rules."""

    def setUp(self):
        call_command('seed_page_contents')
        self.client = APIClient()
        self.admin_user = User.objects.create_superuser(
            username='cmsadmin',
            email='cmsadmin@takhlees.ae',
            password='StrongPassword123!',
        )

    def test_admin_lists_exactly_eight_page_cards(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get('/api/v1/pages/admin/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        pages = response.data['pages']
        self.assertEqual(len(pages), 8)
        self.assertEqual(
            [p['slug'] for p in pages],
            ['home', 'about', 'services', 'branches', 'gallery', 'career', 'blog', 'contact'],
        )

    def test_public_endpoint_returns_seeded_home_sections(self):
        response = self.client.get('/api/v1/pages/public/home/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['sections']), 12)
        self.assertEqual(
            response.data['sections']['hero']['content']['headline'],
            'Your Trusted Business Partner in UAE.',
        )

    def test_admin_section_patch_blocks_over_length_text(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.patch(
            '/api/v1/pages/admin/services/sections/hero/',
            data={
                'content': json.dumps({
                    'eyebrow': 'X' * 80,  # max_length is 30
                    'title': 'Corporate Services & Certifications',
                    'subtitle': 'Valid short subtitle',
                })
            },
            format='multipart',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('eyebrow', response.data['errors'])

    def test_admin_section_patch_saves_foreground_image_crop_and_resets(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.patch(
            '/api/v1/pages/admin/home/sections/editorial_showcase/',
            data={
                'content': json.dumps({
                    'eyebrow': 'CORPORATE SETUP UAE',
                    'title': 'Seamless Business Setup and PRO Services in the UAE',
                    'description': 'Takhlees Transactions LLC delivers Mainland and Free Zone setup.',
                    'cta_label': 'Get a Consultation',
                    'cta_href': '/ae/contact',
                    'pillar_1': 'Business Licensing',
                    'pillar_2': 'Government Relations',
                    'pillar_3': 'Document Clearance',
                    'pillar_4': 'Visa Services',
                }),
                'image__showcase_photo': _make_test_webp(),
                'crop__showcase_photo': json.dumps({'zoom': 0.5, 'focusX': 42, 'focusY': 60}),
                'alt__showcase_photo': 'Custom showcase photo alt',
            },
            format='multipart',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        media = response.data['media']['showcase_photo']
        self.assertTrue(media['is_custom'])
        self.assertEqual(media['zoom'], 0.5)
        self.assertEqual(media['focusX'], 42.0)

        reset_resp = self.client.post(
            '/api/v1/pages/admin/home/sections/editorial_showcase/reset/'
        )
        self.assertEqual(reset_resp.status_code, status.HTTP_200_OK)
        self.assertFalse(reset_resp.data['media']['showcase_photo']['is_custom'])

    def test_impact_supports_dynamic_cards_with_inline_photo_and_caps_shortcuts_at_six(self):
        self.client.force_authenticate(user=self.admin_user)
        metrics = [
            {
                'media_key': f'impact_{i}',
                'value': f'{i * 10}+',
                'label': f'Metric {i}',
                'description': f'Description for metric {i}',
                'highlight_tag': f'Tag {i}',
            }
            for i in range(1, 8)
        ]
        # Valid save with 7 cards + inline image on card #7 + 6 shortcuts
        ok_resp = self.client.patch(
            '/api/v1/pages/admin/home/sections/impact/',
            data={
                'content': json.dumps({
                    'eyebrow': 'Trust • Experience • Results',
                    'title': 'Our Impact in Numbers',
                    'subtitle': 'Trusted across the UAE.',
                    'metrics': metrics,
                    'shortcuts': [
                        {'label': f'Btn {i}', 'target_key': f'impact_{i}'}
                        for i in range(1, 7)
                    ],
                }),
                'image__impact_7': _make_test_webp(),
                'crop__impact_7': json.dumps({'zoom': 1.2, 'focusX': 45, 'focusY': 55}),
                'alt__impact_7': 'Custom seventh card image',
            },
            format='multipart',
        )
        self.assertEqual(ok_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(ok_resp.data['content']['metrics']), 7)
        self.assertTrue(ok_resp.data['media']['impact_7']['is_custom'])

        # 7 shortcut buttons must fail with 400 (capped at max 6)
        bad_resp = self.client.patch(
            '/api/v1/pages/admin/home/sections/impact/',
            data={
                'content': json.dumps({
                    'eyebrow': 'Trust • Experience • Results',
                    'title': 'Our Impact in Numbers',
                    'subtitle': 'Trusted across the UAE.',
                    'metrics': metrics,
                    'shortcuts': [
                        {'label': f'Btn {i}', 'target_key': f'impact_{i}'}
                        for i in range(1, 8)
                    ],
                }),
            },
            format='multipart',
        )
        self.assertEqual(bad_resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('shortcuts', bad_resp.data['errors'])
