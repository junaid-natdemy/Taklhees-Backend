"""Database models for FAQ categories and items."""

from django.db import models

MAX_HOME_CATEGORIES = 5
MIN_FAQS_PER_ACTIVE_CATEGORY = 6


class FaqCategory(models.Model):
    """Represents a FAQ category displayed as a horizontal filter tab."""

    ICON_CHOICES = [
        ('general', 'General'),
        ('company-setup', 'Company Setup'),
        ('pro-services', 'PRO Services'),
        ('visas', 'Visas'),
        ('documentation', 'Documentation'),
    ]

    slug = models.SlugField(max_length=32, unique=True)
    label = models.CharField(max_length=24)
    icon_key = models.CharField(max_length=32, choices=ICON_CHOICES, default='general')
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'FAQ Category'
        verbose_name_plural = 'FAQ Categories'

    def __str__(self) -> str:
        return self.label


class FaqItem(models.Model):
    """Represents an individual FAQ question & answer within a category."""

    category = models.ForeignKey(
        FaqCategory,
        on_delete=models.CASCADE,
        related_name='items',
    )
    question = models.CharField(max_length=120)
    answer = models.TextField(max_length=360)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'FAQ Item'
        verbose_name_plural = 'FAQ Items'

    def __str__(self) -> str:
        return self.question[:80]
