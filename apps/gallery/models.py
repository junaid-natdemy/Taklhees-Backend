"""Database models for Takhlees Business gallery categories and exhibition items."""

from django.db import models
from django.utils.text import slugify


def _unique_slug(model_cls, base_text: str, pk, max_len: int = 120) -> str:
    base_slug = slugify(base_text)[:max_len] or 'item'
    candidate = base_slug
    counter = 1
    while model_cls.objects.filter(slug=candidate).exclude(pk=pk).exists():
        suffix = f'-{counter}'
        candidate = f'{base_slug[:max_len - len(suffix)]}{suffix}'
        counter += 1
    return candidate


class GalleryCategory(models.Model):
    """Represents a curated category in the Takhlees Gallery."""

    sequence_number = models.PositiveIntegerField(default=1, db_index=True)
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=140)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sequence_number', 'id']
        verbose_name = 'Gallery Category'
        verbose_name_plural = 'Gallery Categories'

    def __str__(self) -> str:
        return f'{self.sequence_number:02d} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(GalleryCategory, self.title, self.pk, 120)
        super().save(*args, **kwargs)


class GalleryItem(models.Model):
    """Represents a photograph in the Takhlees Gallery exhibition."""

    category = models.ForeignKey(
        GalleryCategory,
        related_name='items',
        on_delete=models.CASCADE,
    )
    sequence_number = models.PositiveIntegerField(default=1, db_index=True)
    slug = models.SlugField(max_length=140, unique=True)
    title = models.CharField(max_length=160)
    alt_text = models.CharField(max_length=280, blank=True)
    image_file = models.ImageField(
        upload_to='gallery/images/',
        blank=True,
        null=True,
    )
    image_url = models.CharField(max_length=500, blank=True)
    object_position = models.CharField(max_length=40, default='50% 35%')
    is_featured = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sequence_number', 'id']
        verbose_name = 'Gallery Item'
        verbose_name_plural = 'Gallery Items'

    def __str__(self) -> str:
        return f'{self.category.title} — {self.title}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(GalleryItem, self.title, self.pk, 140)
        super().save(*args, **kwargs)
