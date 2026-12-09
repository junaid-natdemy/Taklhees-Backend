"""Database models for Takhlees Business service categories and individual services."""

from django.db import models
from django.utils.text import slugify


def _unique_slug(model_cls, base_text: str, pk, max_len: int = 140) -> str:
    base_slug = slugify(base_text)[:max_len] or 'item'
    candidate = base_slug
    counter = 1
    while model_cls.objects.filter(slug=candidate).exclude(pk=pk).exists():
        suffix = f'-{counter}'
        candidate = f'{base_slug[:max_len - len(suffix)]}{suffix}'
        counter += 1
    return candidate


class ServiceCategory(models.Model):
    """Represents one of the core corporate/government service categories."""

    sequence_number = models.PositiveIntegerField(default=1, db_index=True)
    slug = models.SlugField(max_length=140, unique=True)
    name = models.CharField(max_length=180)
    short_tab_label = models.CharField(max_length=56, blank=True)
    description = models.TextField(blank=True)
    icon_name = models.CharField(max_length=40, default='briefcase')
    landmark_motif = models.CharField(max_length=40, default='burj-khalifa')
    search_keywords = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sequence_number', 'id']
        verbose_name = 'Service Category'
        verbose_name_plural = 'Service Categories'

    def __str__(self) -> str:
        return f'{self.sequence_number:02d} - {self.name}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(ServiceCategory, self.name, self.pk, 140)
        super().save(*args, **kwargs)


class ServiceItem(models.Model):
    """Represents a published corporate or government service inside a ServiceCategory."""

    category = models.ForeignKey(
        ServiceCategory,
        related_name='services',
        on_delete=models.CASCADE,
    )
    sequence_number = models.PositiveIntegerField(default=1, db_index=True)
    slug = models.SlugField(max_length=160, unique=True)
    title = models.CharField(max_length=160)
    authority = models.CharField(max_length=140, blank=True)
    summary = models.TextField(blank=True)
    deliverables = models.JSONField(default=list, blank=True)
    required_documents = models.JSONField(default=list, blank=True)
    eligibility_criteria = models.JSONField(default=list, blank=True)
    process_steps = models.JSONField(default=list, blank=True)
    image = models.ImageField(upload_to='services/images/', blank=True, null=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sequence_number', 'id']
        verbose_name = 'Service Item'
        verbose_name_plural = 'Service Items'

    def __str__(self) -> str:
        return f'{self.category.name} — {self.title}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(ServiceItem, self.title, self.pk, 160)
        super().save(*args, **kwargs)
