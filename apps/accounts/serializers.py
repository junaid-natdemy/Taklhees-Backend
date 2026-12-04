"""Serializers for Takhlees admin & user authentication."""

from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class AdminLoginSerializer(serializers.Serializer):
    """Validate email and password submitted from the admin login form."""

    email = serializers.EmailField(
        required=True,
        error_messages={
            'required': 'Please enter your email address.',
            'blank': 'Please enter your email address.',
            'invalid': 'Please enter a valid email address.',
        },
    )
    password = serializers.CharField(
        required=True,
        trim_whitespace=False,
        write_only=True,
        error_messages={
            'required': 'Please enter your password.',
            'blank': 'Please enter your password.',
        },
    )

    def validate_email(self, value: str) -> str:
        return value.strip().lower()


class AdminUserSerializer(serializers.ModelSerializer):
    """Public profile representation of an authenticated admin user."""

    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'username',
            'first_name',
            'last_name',
            'is_staff',
            'is_superuser',
        ]
        read_only_fields = fields
