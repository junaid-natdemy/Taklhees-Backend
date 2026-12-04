"""Tests for Takhlees Branches admin CRUD and public read endpoints."""

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.authentication import ACCESS_COOKIE_NAME
from apps.branches.models import Branch

User = get_user_model()


class BranchesAPITests(TestCase):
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
        self.auth_cookie = {ACCESS_COOKIE_NAME: token}

        self.branch = Branch.objects.create(
            name='MBZ 12',
            slug='mbz-12',
            sequence_number=1,
            country='UAE',
            location_label='Takhlees Branch',
            is_featured=True,
            is_active=True,
        )

    def test_admin_endpoints_require_authentication(self) -> None:
        res = self.client.get('/api/v1/branches/admin/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_admin_can_list_create_update_delete_branch(self) -> None:
        self.client.cookies[ACCESS_COOKIE_NAME] = self.auth_cookie[ACCESS_COOKIE_NAME]

        # List
        list_res = self.client.get('/api/v1/branches/admin/')
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.data['count'], 1)

        # Create
        create_res = self.client.post(
            '/api/v1/branches/admin/',
            data={
                'name': 'Al Reem Island',
                'sequence_number': 18,
                'country': 'UAE',
                'location_label': 'Takhlees Branch',
                'phone': '+971 2 000 0000',
                'is_featured': True,
                'is_active': True,
            },
            format='json',
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_res.data['slug'], 'al-reem-island')
        branch_id = create_res.data['id']

        # Update
        patch_res = self.client.patch(
            f'/api/v1/branches/admin/{branch_id}/',
            data={'is_featured': False, 'address': 'Abu Dhabi, UAE'},
            format='json',
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertFalse(patch_res.data['is_featured'])
        self.assertEqual(patch_res.data['address'], 'Abu Dhabi, UAE')

        # Delete
        del_res = self.client.delete(f'/api/v1/branches/admin/{branch_id}/')
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Branch.objects.filter(pk=branch_id).exists())

    def test_invalid_image_extension_rejected_with_errors_payload(self) -> None:
        self.client.cookies[ACCESS_COOKIE_NAME] = self.auth_cookie[ACCESS_COOKIE_NAME]
        bad_file = SimpleUploadedFile('malware.exe', b'MZ...', content_type='application/octet-stream')
        res = self.client.post(
            '/api/v1/branches/admin/',
            data={
                'name': 'Bad Upload',
                'image_file': bad_file,
            },
            format='multipart',
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('errors', res.data)

    def test_public_endpoints_return_only_active_branches(self) -> None:
        Branch.objects.create(
            name='Hidden Branch',
            slug='hidden-branch',
            sequence_number=99,
            is_active=False,
        )
        res = self.client.get('/api/v1/branches/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]['slug'], 'mbz-12')

        detail = self.client.get('/api/v1/branches/mbz-12/')
        self.assertEqual(detail.status_code, status.HTTP_200_OK)
        self.assertEqual(detail.data['name'], 'MBZ 12')
