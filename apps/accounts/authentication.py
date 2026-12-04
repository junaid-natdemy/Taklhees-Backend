"""Custom JWT authentication supporting both Bearer headers and HttpOnly cookies."""

from rest_framework_simplejwt.authentication import JWTAuthentication


ACCESS_COOKIE_NAME = 'takhlees_access_token'
REFRESH_COOKIE_NAME = 'takhlees_refresh_token'


class CookieOrHeaderJWTAuthentication(JWTAuthentication):
    """
    Authenticate requests via Authorization Bearer header first, falling back
    to the HttpOnly SimpleJWT cookie set by Django on admin login.
    """

    def authenticate(self, request):
        header = self.get_header(request)
        if header is not None:
            return super().authenticate(request)

        raw_token = request.COOKIES.get(ACCESS_COOKIE_NAME)
        if not raw_token:
            return None

        validated_token = self.get_validated_token(raw_token)
        return self.get_user(validated_token), validated_token
