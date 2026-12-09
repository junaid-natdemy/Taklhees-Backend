"""Database models for Takhlees Business Contact Enquiries and Service Proposals."""

from django.core.files.storage import storages
from django.db import models


def _next_reference(model_cls, prefix: str) -> str:
    last = model_cls.objects.order_by('-id').values_list('id', flat=True).first() or 0
    return f'{prefix}-{last + 1:04d}'


class ContactEnquiry(models.Model):
    """General contact enquiry submitted via /ae/contact."""

    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_review', 'In Review'),
        ('contacted', 'Contacted'),
        ('resolved', 'Resolved'),
        ('archived', 'Archived'),
    ]

    PRIORITY_CHOICES = [
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    reference_code = models.CharField(max_length=24, unique=True, blank=True)
    full_name = models.CharField(max_length=120)
    email = models.EmailField(max_length=254)
    phone = models.CharField(max_length=32)
    country = models.CharField(max_length=64)
    branch_name = models.CharField(max_length=120, blank=True)
    branch_slug = models.SlugField(max_length=140, blank=True, db_index=True)
    service = models.CharField(max_length=180, blank=True)
    message = models.TextField()

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='new', db_index=True
    )
    priority = models.CharField(
        max_length=16, choices=PRIORITY_CHOICES, default='normal', db_index=True
    )
    admin_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']
        verbose_name = 'Contact Enquiry'
        verbose_name_plural = 'Contact Enquiries'

    def __str__(self) -> str:
        return f'{self.reference_code or "CON"} · {self.full_name}'

    def save(self, *args, **kwargs):
        if not self.reference_code:
            self.reference_code = _next_reference(ContactEnquiry, 'TKH-CON')
        super().save(*args, **kwargs)


class ServiceProposal(models.Model):
    """Service consultation & proposal request submitted from /ae/services/...#request-proposal."""

    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_review', 'In Review'),
        ('quoted', 'Quoted'),
        ('resolved', 'Resolved'),
        ('archived', 'Archived'),
    ]

    PRIORITY_CHOICES = [
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    reference_code = models.CharField(max_length=24, unique=True, blank=True)
    full_name = models.CharField(max_length=120)
    email = models.EmailField(max_length=254)
    phone = models.CharField(max_length=32)
    nationality = models.CharField(max_length=64)
    emirate = models.CharField(max_length=64, blank=True)
    service = models.CharField(max_length=180, blank=True)
    category = models.CharField(max_length=140, blank=True)
    message = models.TextField()

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='new', db_index=True
    )
    priority = models.CharField(
        max_length=16, choices=PRIORITY_CHOICES, default='normal', db_index=True
    )
    admin_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']
        verbose_name = 'Service Proposal'
        verbose_name_plural = 'Service Proposals'

    def __str__(self) -> str:
        return f'{self.reference_code or "PRP"} · {self.full_name}'

    def save(self, *args, **kwargs):
        if not self.reference_code:
            self.reference_code = _next_reference(ServiceProposal, 'TKH-PRP')
        super().save(*args, **kwargs)


def _private_media_storage():
    return storages['private']


class ProposalAttachment(models.Model):
    """Supporting document uploaded alongside a ServiceProposal."""

    proposal = models.ForeignKey(
        ServiceProposal,
        related_name='attachments',
        on_delete=models.CASCADE,
    )
    file = models.FileField(
        upload_to='enquiries/proposals/%Y/%m/',
        storage=_private_media_storage,
    )
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=120, blank=True)
    file_size = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Proposal Attachment'
        verbose_name_plural = 'Proposal Attachments'

    def __str__(self) -> str:
        return self.original_name


class NewsletterSubscriber(models.Model):
    """Subscriber to The Takhlees Business Briefing."""

    STATUS_CHOICES = [
        ('subscribed', 'Subscribed'),
        ('unsubscribed', 'Unsubscribed'),
    ]

    email = models.EmailField(max_length=254, unique=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='subscribed',
        db_index=True,
    )
    source = models.CharField(max_length=64, default='business-briefing')
    subscribed_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-subscribed_at', '-id']
        verbose_name = 'Newsletter Subscriber'
        verbose_name_plural = 'Newsletter Subscribers'

    def __str__(self) -> str:
        return f'{self.email} ({self.status})'

    def save(self, *args, **kwargs):
        self.email = (self.email or '').strip().lower()
        super().save(*args, **kwargs)
