"""Models for Takhlees Business career opportunities and applications."""

import uuid

from django.core.files.storage import storages
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class JobOpening(models.Model):
    """Published and active job vacancy displayed on /ae/career."""

    class EmploymentTypeChoices(models.TextChoices):
        FULL_TIME = 'full-time', 'Full-time'
        PART_TIME = 'part-time', 'Part-time'
        CONTRACT = 'contract', 'Contract'
        INTERNSHIP = 'internship', 'Internship'
        REMOTE = 'remote', 'Remote'

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    department = models.CharField(max_length=100, db_index=True)
    location = models.CharField(max_length=100, db_index=True)
    employment_type = models.CharField(
        max_length=24,
        choices=EmploymentTypeChoices.choices,
        default=EmploymentTypeChoices.FULL_TIME,
        db_index=True,
    )
    summary = models.TextField(blank=True, default='')
    description = models.TextField(blank=True, default='')
    responsibilities = models.JSONField(default=list, blank=True)
    qualifications = models.JSONField(default=list, blank=True)
    skills = models.JSONField(default=list, blank=True)
    experience_requirements = models.TextField(blank=True, default='')
    benefits = models.JSONField(default=list, blank=True)
    additional_info = models.TextField(blank=True, default='')
    application_url = models.URLField(max_length=500, blank=True, default='')
    icon = models.CharField(max_length=32, blank=True, default='briefcase')

    is_new = models.BooleanField(default=False, db_index=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    published_at = models.DateTimeField(default=timezone.now, db_index=True)
    display_order = models.PositiveIntegerField(default=1, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', 'display_order', '-published_at', '-id']
        verbose_name = 'Job Opening'
        verbose_name_plural = 'Job Openings'

    def __str__(self) -> str:
        return f'{self.title} ({self.location})'

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:160] or 'job-opening'
            candidate = base_slug
            counter = 1
            while JobOpening.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f'{base_slug[:150]}-{counter}'
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)


def generate_application_reference() -> str:
    """Generate a unique human-readable career application reference."""
    return f'TKH-CAR-{uuid.uuid4().hex[:6].upper()}'


def _private_media_storage():
    return storages['private']


class JobApplication(models.Model):
    """Candidate application submitted for a specific published JobOpening."""

    class StatusChoices(models.TextChoices):
        NEW = 'new', 'New'
        REVIEWED = 'reviewed', 'Reviewed'
        SHORTLISTED = 'shortlisted', 'Shortlisted'
        ARCHIVED = 'archived', 'Archived'

    job = models.ForeignKey(
        JobOpening,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    job_title_snapshot = models.CharField(max_length=160)
    reference_code = models.CharField(
        max_length=24,
        unique=True,
        default=generate_application_reference,
        editable=False,
    )

    full_name = models.CharField(max_length=120)
    email = models.EmailField(db_index=True)
    phone = models.CharField(max_length=32)
    current_location = models.CharField(max_length=100)
    years_of_experience = models.CharField(max_length=40, blank=True, default='')
    notice_period = models.CharField(max_length=60, blank=True, default='')
    cover_letter = models.TextField(blank=True, default='', max_length=2500)

    cv_file = models.FileField(
        upload_to='careers/applications/',
        storage=_private_media_storage,
    )
    cv_original_name = models.CharField(max_length=255, blank=True, default='')
    cv_size_bytes = models.PositiveIntegerField(default=0)

    status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.NEW,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']
        verbose_name = 'Job Application'
        verbose_name_plural = 'Job Applications'

    def __str__(self) -> str:
        return f'{self.reference_code} — {self.full_name} ({self.job_title_snapshot})'
