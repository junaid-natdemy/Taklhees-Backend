"""Models for Takhlees Business page content CMS."""

from django.db import models


class PageContent(models.Model):
    """Represents one of the 8 managed public pages in the CMS."""

    slug = models.SlugField(max_length=60, unique=True)
    title = models.CharField(max_length=100)
    route = models.CharField(max_length=120)
    description = models.CharField(max_length=240, blank=True)
    display_order = models.PositiveIntegerField(default=1, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Page Content'
        verbose_name_plural = 'Page Contents'

    def __str__(self) -> str:
        return f'{self.title} ({self.route})'


class PageSection(models.Model):
    """Represents an ordered editable section belonging to a PageContent."""

    page = models.ForeignKey(
        PageContent,
        on_delete=models.CASCADE,
        related_name='sections',
    )
    section_key = models.SlugField(max_length=80)
    title = models.CharField(max_length=120)
    description = models.CharField(max_length=240, blank=True)
    display_order = models.PositiveIntegerField(default=1, db_index=True)
    content = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        unique_together = ('page', 'section_key')
        verbose_name = 'Page Section'
        verbose_name_plural = 'Page Sections'

    def __str__(self) -> str:
        return f'{self.page.slug}.{self.section_key}'


class PageSectionMedia(models.Model):
    """Stores an uploaded foreground image and framing crop for a section slot."""

    section = models.ForeignKey(
        PageSection,
        on_delete=models.CASCADE,
        related_name='media_slots',
    )
    slot_key = models.SlugField(max_length=80)
    image_file = models.ImageField(upload_to='pages/', blank=True, null=True)
    alt_text = models.CharField(max_length=180, blank=True)
    crop = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('section', 'slot_key')
        verbose_name = 'Page Section Media'
        verbose_name_plural = 'Page Section Media'

    def __str__(self) -> str:
        return f'{self.section.page.slug}.{self.section.section_key}.{self.slot_key}'


class HeroDriftCard(models.Model):
    """Represents one of the 12 cards (4 per column) in the UAE Home Hero 3D DriftWall."""

    COLUMN_CHOICES = [
        (1, 'Column 1 — Left Compact'),
        (2, 'Column 2 — Center Wide Showcase'),
        (3, 'Column 3 — Right Compact'),
    ]

    TONE_CHOICES = [
        ('emerald', 'Emerald'),
        ('gold', 'Gold'),
        ('crimson', 'Crimson'),
    ]

    column_index = models.PositiveSmallIntegerField(
        choices=COLUMN_CHOICES, default=1, db_index=True
    )
    sequence_number = models.PositiveSmallIntegerField(default=1, db_index=True)
    title = models.CharField(max_length=32)
    category_caption = models.CharField(max_length=28)
    tone = models.CharField(
        max_length=16, choices=TONE_CHOICES, default='emerald'
    )
    image = models.ImageField(
        upload_to='hero/driftwall/', blank=True, null=True
    )
    image_url = models.CharField(max_length=500, blank=True)
    target_href = models.CharField(max_length=240, default='/ae/services')
    is_active = models.BooleanField(default=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['column_index', 'sequence_number', 'id']
        verbose_name = 'Hero DriftWall Card'
        verbose_name_plural = 'Hero DriftWall Cards'

    def __str__(self) -> str:
        return f'Col {self.column_index} · #{self.sequence_number} {self.title}'
