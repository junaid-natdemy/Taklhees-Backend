"""Database models for Trust & Certificates ('Proof Behind Every Promise')."""

from django.db import models
from django.utils.text import slugify


def _unique_slug(model_cls, base_text: str, pk, max_len: int = 80) -> str:
    base_slug = slugify(base_text)[:max_len] or 'item'
    candidate = base_slug
    counter = 1
    while model_cls.objects.filter(slug=candidate).exclude(pk=pk).exists():
        suffix = f'-{counter}'
        candidate = f'{base_slug[:max_len - len(suffix)]}{suffix}'
        counter += 1
    return candidate


class TrustCategory(models.Model):
    """Category grouping for Trust & Recognition exhibition tabs."""

    slug = models.SlugField(max_length=80, unique=True)
    label = models.CharField(max_length=24)
    display_order = models.PositiveIntegerField(default=1, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Trust Category'
        verbose_name_plural = 'Trust Categories'

    def __str__(self) -> str:
        return f'{self.display_order:02d} - {self.label}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(TrustCategory, self.label, self.pk, 80)
        super().save(*args, **kwargs)


class TrustDocument(models.Model):
    """Certificate, partnership, or recognition record displayed in Trust & Recognition."""

    category = models.ForeignKey(
        TrustCategory,
        related_name='documents',
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=56)
    badge_label = models.CharField(max_length=28, default='Verified Document')
    issuer = models.CharField(max_length=60)
    description = models.CharField(max_length=220)
    issue_date = models.CharField(max_length=24)
    valid_until = models.CharField(max_length=24)
    ref_no = models.CharField(max_length=24)
    certificate_image = models.ImageField(
        upload_to='trust/certificates/',
        blank=True,
        null=True,
    )
    display_order = models.PositiveIntegerField(default=1, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Trust Document'
        verbose_name_plural = 'Trust Documents'

    def __str__(self) -> str:
        return f'{self.category.label} — {self.title}'
