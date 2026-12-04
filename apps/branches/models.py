"""Models for Takhlees Business regional branches."""

import uuid
from django.db import models


class Branch(models.Model):
    """Represents a physical Takhlees Business branch location."""

    class CountryChoices(models.TextChoices):
        UAE = 'UAE', 'UAE'
        INDIA = 'INDIA', 'India'
        BOTH = 'BOTH', 'Both'

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    sequence_number = models.PositiveIntegerField(default=1, db_index=True)
    country = models.CharField(
        max_length=10,
        choices=CountryChoices.choices,
        default=CountryChoices.UAE,
        db_index=True,
    )
    location_label = models.CharField(max_length=120, default='Takhlees Branch')
    description = models.TextField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    working_hours = models.CharField(max_length=160, blank=True)
    google_maps_url = models.URLField(max_length=500, blank=True)

    image_file = models.ImageField(upload_to='branches/', blank=True, null=True)
    image_path = models.CharField(max_length=300, blank=True)
    hero_image_path = models.CharField(max_length=300, blank=True)
    hero_image_position = models.CharField(max_length=40, default='64% 55%')
    image_framing = models.JSONField(default=dict, blank=True)

    services = models.JSONField(default=list, blank=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sequence_number', 'id']
        verbose_name = 'Branch'
        verbose_name_plural = 'Branches'

    def __str__(self) -> str:
        return f'{self.sequence_number:02d} - {self.name}'

    @property
    def resolved_image(self) -> str:
        if self.image_file:
            return self.image_file.url
        return self.image_path

    def save(self, *args, **kwargs) -> None:
        needs_id_slug = not self.slug
        if needs_id_slug and self.pk is None:
            self.slug = f'pending-{uuid.uuid4().hex[:12]}'
        super().save(*args, **kwargs)
        if needs_id_slug:
            candidate = str(self.pk)
            if not Branch.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                self.slug = candidate
                Branch.objects.filter(pk=self.pk).update(slug=candidate)
