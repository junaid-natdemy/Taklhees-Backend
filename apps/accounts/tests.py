"""Tests for Django admin authentication API endpoints."""

import os
from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .authentication import ACCESS_COOKIE_NAME, REFRESH_COOKIE_NAME


class AdminAuthAPITests(APITestCase):
    """Verify .env credential auth, SimpleJWT cookies, /me guard, and logout."""

    ENV_VARS = {
        'ADMIN_LOGIN_EMAIL': 'admin@takhleesbusiness.com',
        'ADMIN_LOGIN_PASSWORD': 'Takhlees@TestPassword2026',
    }

    def test_login_validation_error_format(self):
        url = reverse('v1:accounts:login')
        res = self.client.post(url, {'email': 'not-an-email', 'password': ''}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('errors', res.data)
        self.assertIn('email', res.data['errors'])
        self.assertIn('password', res.data['errors'])

    def test_login_invalid_credentials_returns_401(self):
        url = reverse('v1:accounts:login')
        with patch.dict(os.environ, self.ENV_VARS):
            res = self.client.post(
                url,
                {'email': 'admin@takhleesbusiness.com', 'password': 'wrong-password'},
                format='json',
            )
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn(ACCESS_COOKIE_NAME, res.cookies)

    def test_login_valid_env_credentials_issues_cookies_and_me_works(self):
        login_url = reverse('v1:accounts:login')
        me_url = reverse('v1:accounts:me')
        logout_url = reverse('v1:accounts:logout')

        with patch.dict(os.environ, self.ENV_VARS):
            login_res = self.client.post(
                login_url,
                {
                    'email': '  ADMIN@takhleesbusiness.com ',
                    'password': self.ENV_VARS['ADMIN_LOGIN_PASSWORD'],
                },
                format='json',
            )

        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertTrue(login_res.data['ok'])
        self.assertEqual(login_res.data['user']['email'], 'admin@takhleesbusiness.com')
        self.assertTrue(login_res.data['user']['is_staff'])
        self.assertIn(ACCESS_COOKIE_NAME, login_res.cookies)
        self.assertIn(REFRESH_COOKIE_NAME, login_res.cookies)
        self.assertTrue(login_res.cookies[ACCESS_COOKIE_NAME]['httponly'])

        # Cookie-based authenticated /me request
        me_res = self.client.get(me_url)
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data['user']['email'], 'admin@takhleesbusiness.com')

        # Logout clears cookies and blocks /me
        logout_res = self.client.post(logout_url)
        self.assertEqual(logout_res.status_code, status.HTTP_200_OK)
        self.assertEqual(logout_res.cookies[ACCESS_COOKIE_NAME].value, '')

        me_after_logout = self.client.get(me_url)
        self.assertEqual(me_after_logout.status_code, status.HTTP_401_UNAUTHORIZED)
