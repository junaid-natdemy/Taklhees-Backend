"""Database models for Takhlees Business editorial blog categories and articles."""

from django.db import models
from django.utils import timezone
from django.utils.text import slugify


def _unique_slug(model_cls, base_text: str, pk, max_len: int = 160) -> str:
    base_slug = slugify(base_text)[:max_len] or 'article'
    candidate = base_slug
    counter = 1
    while model_cls.objects.filter(slug=candidate).exclude(pk=pk).exists():
        suffix = f'-{counter}'
        candidate = f'{base_slug[:max_len - len(suffix)]}{suffix}'
        counter += 1
    return candidate


class BlogCategory(models.Model):
    """Category grouping for Takhlees UAE business & regulatory journal articles."""

    ICON_CHOICES = [
        ('shield', 'Shield (Compliance / Permits)'),
        ('file', 'File (Licensing / PRO)'),
        ('stethoscope', 'Stethoscope (Healthcare)'),
        ('briefcase', 'Briefcase (Business Setup)'),
        ('building', 'Building (Corporate / Free Zone)'),
    ]

    sequence_number = models.PositiveIntegerField(default=1, db_index=True)
    slug = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=60)
    icon_name = models.CharField(
        max_length=24, choices=ICON_CHOICES, default='file'
    )
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sequence_number', 'id']
        verbose_name = 'Blog Category'
        verbose_name_plural = 'Blog Categories'

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(BlogCategory, self.name, self.pk, 80)
        super().save(*args, **kwargs)


class BlogPost(models.Model):
    """Full structured editorial article supporting executive overview, TOC blocks, and SEO."""

    AUTHOR_TYPE_CHOICES = [
        ('person', 'Person'),
        ('organization', 'Organization'),
    ]

    category = models.ForeignKey(
        BlogCategory,
        related_name='posts',
        on_delete=models.PROTECT,
    )
    sequence_number = models.PositiveIntegerField(default=1, db_index=True)
    slug = models.SlugField(max_length=160, unique=True)
    title = models.CharField(max_length=180)
    excerpt = models.TextField()

    cover_image = models.ImageField(
        upload_to='blog/covers/', blank=True, null=True
    )
    cover_image_url = models.CharField(max_length=500, blank=True)
    cover_image_alt = models.CharField(max_length=240, blank=True)

    published_at = models.DateField(default=timezone.localdate, db_index=True)
    scheduled_for = models.DateTimeField(null=True, blank=True, db_index=True)
    reading_time_minutes = models.PositiveIntegerField(default=5)

    # Author info
    author_name = models.CharField(
        max_length=120, default='Takhlees Corporate Setup Team'
    )
    author_role = models.CharField(
        max_length=120, default='Business Formation Specialists'
    )
    author_type = models.CharField(
        max_length=20, choices=AUTHOR_TYPE_CHOICES, default='organization'
    )
    author_bio = models.TextField(blank=True)

    # Executive overview & introduction
    overview_heading = models.CharField(max_length=180, blank=True)
    introduction = models.JSONField(default=list, blank=True)
    quick_facts = models.JSONField(default=list, blank=True)
    key_takeaway = models.JSONField(default=dict, blank=True)

    # Structured body sections & rich editorial blocks
    sections = models.JSONField(default=list, blank=True)
    blocks = models.JSONField(default=list, blank=True)

    # Conclusion & takeaways
    conclusion_heading = models.CharField(max_length=180, blank=True)
    conclusion_content = models.TextField(blank=True)
    key_takeaways = models.JSONField(default=list, blank=True)

    is_featured = models.BooleanField(default=False, db_index=True)
    show_on_home = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)
    show_in_listing = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-published_at', 'sequence_number', '-id']
        verbose_name = 'Blog Post'
        verbose_name_plural = 'Blog Posts'

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(BlogPost, self.title, self.pk, 160)
        super().save(*args, **kwargs)


def publish_due_scheduled_posts() -> int:
    """Promote any scheduled blog posts whose scheduled_for timestamp has arrived."""
    now = timezone.now()
    due_posts = list(
        BlogPost.objects.filter(
            is_published=False,
            scheduled_for__isnull=False,
            scheduled_for__lte=now,
        )
    )
    if not due_posts:
        return 0

    for post in due_posts:
        post.is_published = True
        if post.scheduled_for:
            post.published_at = timezone.localdate(post.scheduled_for)
        post.scheduled_for = None
        post.save(
            update_fields=[
                'is_published',
                'published_at',
                'scheduled_for',
                'updated_at',
            ]
        )
    return len(due_posts)
