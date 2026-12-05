"""Models for Takhlees Business client testimonials & success stories."""

from django.db import models


def compute_initials(name: str) -> str:
    """Derive 1-2 uppercase monogram letters from a client's full name."""
    parts = [part for part in (name or '').strip().split() if part]
    if not parts:
        return 'TB'
    if len(parts) == 1:
        return parts[0][:2].upper()
    return f'{parts[0][0]}{parts[-1][0]}'.upper()


class Testimonial(models.Model):
    """Client review displayed in 'Trusted by Businesses Across the UAE'."""

    class CountryChoices(models.TextChoices):
        UAE = 'UAE', 'UAE'
        INDIA = 'INDIA', 'India'
        BOTH = 'BOTH', 'Both'

    class SourceChoices(models.TextChoices):
        ADMIN = 'admin', 'Admin Added'
        USER = 'user', 'Client Submitted'

    class StatusChoices(models.TextChoices):
        PENDING = 'pending', 'Pending Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Hidden / Rejected'

    class IconChoices(models.TextChoices):
        BUILDING = 'building', 'Business Setup'
        USERS = 'users', 'PRO & Workforce'
        AWARD = 'award', 'Golden Visa'
        BRIEFCASE = 'briefcase', 'Corporate Services'
        SHIELD = 'shield', 'Family Residency'
        FILE_CHECK = 'file-check', 'Attestation & Typing'
        GLOBE = 'globe', 'Global Advisory'
        LANDMARK = 'landmark', 'Government Approvals'
        CHECK_CIRCLE = 'check-circle', 'Licensing & Clearances'

    name = models.CharField(max_length=60)
    role = models.CharField(max_length=80, blank=True, default='')
    quote = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    icon = models.CharField(
        max_length=24,
        choices=IconChoices.choices,
        default=IconChoices.BUILDING,
    )

    avatar_file = models.ImageField(
        upload_to='testimonials/',
        blank=True,
        null=True,
    )
    avatar_path = models.CharField(max_length=300, blank=True, default='')

    country = models.CharField(
        max_length=10,
        choices=CountryChoices.choices,
        default=CountryChoices.UAE,
        db_index=True,
    )
    column = models.PositiveSmallIntegerField(default=1, db_index=True)
    source = models.CharField(
        max_length=10,
        choices=SourceChoices.choices,
        default=SourceChoices.ADMIN,
        db_index=True,
    )
    status = models.CharField(
        max_length=12,
        choices=StatusChoices.choices,
        default=StatusChoices.APPROVED,
        db_index=True,
    )
    display_order = models.PositiveIntegerField(default=1, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['column', 'display_order', '-created_at', 'id']
        verbose_name = 'Success Story'
        verbose_name_plural = 'Success Stories'

    def __str__(self) -> str:
        return f'{self.name} ({self.rating}/5 • {self.source})'

    @property
    def resolved_avatar(self) -> str:
        if self.avatar_file:
            return self.avatar_file.url
        return self.avatar_path or ''

    @property
    def resolved_initials(self) -> str:
        return compute_initials(self.name)
