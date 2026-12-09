"""Idempotent seed command populating the 12 default Hero DriftWall cards."""

from django.core.management.base import BaseCommand
from apps.pages.models import HeroDriftCard

DRIFTWALL_SEEDS = [
    # Column 1 (Left — Compact)
    {
        'column_index': 1,
        'sequence_number': 1,
        'title': 'Business Setup',
        'category_caption': 'MAINLAND & FZ',
        'tone': 'emerald',
        'image_url': '/images/driftwall/business-handshake.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 1,
        'sequence_number': 2,
        'title': 'PRO Clearing',
        'category_caption': 'GOVERNMENT',
        'tone': 'gold',
        'image_url': '/images/driftwall/document-signing.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 1,
        'sequence_number': 3,
        'title': 'Trade Licence',
        'category_caption': 'DED & ADDED',
        'tone': 'emerald',
        'image_url': '/images/driftwall/team-consultation.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 1,
        'sequence_number': 4,
        'title': 'MOFA Attestation',
        'category_caption': 'LEGALISATION',
        'tone': 'crimson',
        'image_url': '/images/driftwall/meeting-partners.webp',
        'target_href': '/ae/services',
    },
    # Column 2 (Center — Featured Wide)
    {
        'column_index': 2,
        'sequence_number': 1,
        'title': 'Company Formation UAE',
        'category_caption': 'MAINLAND & FREE ZONE',
        'tone': 'emerald',
        'image_url': '/images/driftwall/corporate-towers.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 2,
        'sequence_number': 2,
        'title': 'DOH Medical Licensing',
        'category_caption': 'HEALTHCARE & CLINICS',
        'tone': 'gold',
        'image_url': '/images/driftwall/classroom-training.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 2,
        'sequence_number': 3,
        'title': 'Corporate PRO Support',
        'category_caption': 'TASHEEL & TAWJEEH',
        'tone': 'emerald',
        'image_url': '/images/driftwall/skyline-sunset.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 2,
        'sequence_number': 4,
        'title': 'VAT & Corporate Tax',
        'category_caption': 'FTA COMPLIANCE',
        'tone': 'gold',
        'image_url': '/images/driftwall/dubai-highway-night.webp',
        'target_href': '/ae/services',
    },
    # Column 3 (Right — Compact)
    {
        'column_index': 3,
        'sequence_number': 1,
        'title': 'ADMCC & Civil Defence',
        'category_caption': 'PERMITS',
        'tone': 'crimson',
        'image_url': '/images/driftwall/construction-crane.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 3,
        'sequence_number': 2,
        'title': 'Family & Golden Visa',
        'category_caption': 'RESIDENCY',
        'tone': 'emerald',
        'image_url': '/images/driftwall/team-consultation.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 3,
        'sequence_number': 3,
        'title': 'ICV & ISO Certified',
        'category_caption': 'ADVISORY',
        'tone': 'gold',
        'image_url': '/images/driftwall/corporate-towers.webp',
        'target_href': '/ae/services',
    },
    {
        'column_index': 3,
        'sequence_number': 4,
        'title': 'Ejari & Tawtheeq',
        'category_caption': 'LEASING',
        'tone': 'emerald',
        'image_url': '/images/driftwall/document-signing.webp',
        'target_href': '/ae/services',
    },
]


class Command(BaseCommand):
    help = 'Seed the 12 default Hero DriftWall cards idempotently.'

    def handle(self, *args, **options):
        created_count = 0
        for row in DRIFTWALL_SEEDS:
            _, created = HeroDriftCard.objects.get_or_create(
                column_index=row['column_index'],
                sequence_number=row['sequence_number'],
                defaults=row,
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {HeroDriftCard.objects.count()} Hero DriftWall cards ({created_count} created).'
            )
        )
