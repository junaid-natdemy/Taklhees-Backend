"""Authentication views for admin.takhleesbusiness.com backed by SimpleJWT."""

import hashlib
import hmac
import os

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .authentication import (
    ACCESS_COOKIE_NAME,
    CookieOrHeaderJWTAuthentication,
    REFRESH_COOKIE_NAME,
)
from .serializers import AdminLoginSerializer, AdminUserSerializer

User = get_user_model()


def _constant_time_equal(candidate: str, expected: str) -> bool:
    digest_a = hashlib.sha256(candidate.encode('utf-8')).digest()
    digest_b = hashlib.sha256(expected.encode('utf-8')).digest()
    return hmac.compare_digest(digest_a, digest_b)


def _is_secure_cookie(request) -> bool:
    forwarded_proto = request.META.get('HTTP_X_FORWARDED_PROTO', '')
    if forwarded_proto:
        return forwarded_proto.split(',')[0].strip().lower() == 'https'
    return request.is_secure()


def _set_jwt_cookies(response: Response, access: str, refresh: str, request) -> None:
    secure = _is_secure_cookie(request)
    access_max_age = int(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds())
    refresh_max_age = int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds())

    response.set_cookie(
        key=ACCESS_COOKIE_NAME,
        value=access,
        max_age=access_max_age,
        httponly=True,
        samesite='Lax',
        secure=secure,
        path='/',
    )
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh,
        max_age=refresh_max_age,
        httponly=True,
        samesite='Lax',
        secure=secure,
        path='/',
    )


def _clear_jwt_cookies(response: Response, request) -> None:
    secure = _is_secure_cookie(request)
    for cookie_name in (ACCESS_COOKIE_NAME, REFRESH_COOKIE_NAME):
        response.set_cookie(
            key=cookie_name,
            value='',
            max_age=0,
            httponly=True,
            samesite='Lax',
            secure=secure,
            path='/',
        )


def _authenticate_admin_user(request, email: str, password: str):
    """
    Validate credentials against backend .env ADMIN_LOGIN_EMAIL / ADMIN_LOGIN_PASSWORD
    first (syncing the staff superuser account cleanly), with Django User fallback.
    """
    env_email = os.environ.get('ADMIN_LOGIN_EMAIL', '').strip().lower()
    env_password = os.environ.get('ADMIN_LOGIN_PASSWORD', '')

    if env_email and env_password:
        email_ok = _constant_time_equal(email, env_email)
        password_ok = _constant_time_equal(password, env_password)
        if email_ok and password_ok:
            user, created = User.objects.get_or_create(
                username=env_email,
                defaults={
                    'email': env_email,
                    'is_staff': True,
                    'is_superuser': True,
                    'is_active': True,
                    'first_name': 'Takhlees',
                    'last_name': 'Admin',
                },
            )
            update_fields: list[str] = []
            if user.email != env_email:
                user.email = env_email
                update_fields.append('email')
            if not user.is_staff:
                user.is_staff = True
                update_fields.append('is_staff')
            if not user.is_superuser:
                user.is_superuser = True
                update_fields.append('is_superuser')
            if not user.is_active:
                user.is_active = True
                update_fields.append('is_active')
            if created:
                user.set_unusable_password()
                user.save()
            elif update_fields:
                user.save(update_fields=update_fields)
            return user, True

    # Fallback: check database staff users registered in Django Auth
    db_user = User.objects.filter(email__iexact=email, is_active=True, is_staff=True).first()
    if db_user is not None:
        authed = authenticate(request=request, username=db_user.username, password=password)
        if authed is not None and authed.is_staff:
            return authed, True

    has_config = bool(env_email and env_password) or User.objects.filter(is_staff=True, is_active=True).exists()
    return None, has_config


class AdminLoginView(APIView):
    """Authenticate admin credentials and issue SimpleJWT cookies & tokens."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        request=AdminLoginSerializer,
        responses={
            200: OpenApiResponse(description='Login successful; SimpleJWT cookies & tokens returned.'),
            400: OpenApiResponse(description='Validation failed.'),
            401: OpenApiResponse(description='Invalid email or password.'),
        },
        tags=['Accounts'],
    )
    def post(self, request):
        serializer = AdminLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    'errors': serializer.errors,
                    'message': next(iter(serializer.errors.values()))[0],
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        user, configured = _authenticate_admin_user(request, email, password)
        if not configured:
            return Response(
                {
                    'message': (
                        'Admin login credentials are not configured on the Django server.'
                    )
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        if user is None:
            return Response(
                {'message': 'Invalid email or password.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        response = Response(
            {
                'ok': True,
                'access': access_token,
                'refresh': refresh_token,
                'user': AdminUserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )
        _set_jwt_cookies(response, access_token, refresh_token, request)
        return response


class AdminLogoutView(APIView):
    """Clear admin SimpleJWT cookies cleanly."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        responses={200: OpenApiResponse(description='Admin cookies cleared.')},
        tags=['Accounts'],
    )
    def post(self, request):
        response = Response({'ok': True}, status=status.HTTP_200_OK)
        _clear_jwt_cookies(response, request)
        return response


class AdminMeView(APIView):
    """Verify active SimpleJWT admin session and return user metadata."""

    authentication_classes = [CookieOrHeaderJWTAuthentication]
    permission_classes = [IsAdminUser]

    @extend_schema(
        responses={
            200: AdminUserSerializer,
            401: OpenApiResponse(description='Not authenticated.'),
            403: OpenApiResponse(description='Admin privileges required.'),
        },
        tags=['Accounts'],
    )
    def get(self, request):
        return Response(
            {
                'authenticated': True,
                'user': AdminUserSerializer(request.user).data,
            },
            status=status.HTTP_200_OK,
        )


class AdminTokenRefreshView(APIView):
    """Rotate/refresh access token from HttpOnly cookie or JSON body."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        responses={
            200: OpenApiResponse(description='Access token refreshed.'),
            401: OpenApiResponse(description='Refresh token missing or invalid.'),
        },
        tags=['Accounts'],
    )
    def post(self, request):
        raw_refresh = request.data.get('refresh') or request.COOKIES.get(REFRESH_COOKIE_NAME)
        if not raw_refresh:
            return Response(
                {'message': 'Refresh token missing.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            refresh = RefreshToken(raw_refresh)
            user_id = refresh.get('user_id')
            user = User.objects.filter(id=user_id, is_active=True, is_staff=True).first()
            if user is None:
                return Response(
                    {'message': 'Invalid admin session.'},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if settings.SIMPLE_JWT.get('ROTATE_REFRESH_TOKENS'):
                rotated_refresh = RefreshToken.for_user(user)
                new_access = str(rotated_refresh.access_token)
                new_refresh = str(rotated_refresh)
            else:
                new_access = str(refresh.access_token)
                new_refresh = str(refresh)

            response = Response(
                {
                    'ok': True,
                    'access': new_access,
                    'refresh': new_refresh,
                },
                status=status.HTTP_200_OK,
            )
            _set_jwt_cookies(response, new_access, new_refresh, request)
            return response
        except TokenError:
            response = Response(
                {'message': 'Refresh token is invalid or expired.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )
            _clear_jwt_cookies(response, request)
            return response
