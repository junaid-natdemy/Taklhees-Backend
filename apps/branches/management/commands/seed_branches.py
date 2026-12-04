"""Management command to seed the 17 canonical Takhlees branches."""

from urllib.parse import quote_plus
from django.core.management.base import BaseCommand
from apps.branches.models import Branch


def _maps_url(branch_name: str) -> str:
    return f'https://www.google.com/maps/search/?api=1&query={quote_plus(f"Takhlees {branch_name} UAE")}'


DEFAULT_SERVICES = [
    {'id': 'business-setup', 'title': 'Business Setup', 'href': '/ae/services#business-setup', 'icon': 'building'},
    {'id': 'pro-services', 'title': 'PRO Services', 'href': '/ae/services#pro-services', 'icon': 'file-text'},
    {'id': 'document-clearing', 'title': 'Document Clearing', 'href': '/ae/services#visas', 'icon': 'layers'},
    {'id': 'government-transactions', 'title': 'Government Transactions', 'href': '/ae/services#certifications', 'icon': 'landmark'},
]

CANONICAL_BRANCHES = [
    {'sequence_number': 1, 'slug': 'mbz-12', 'name': 'MBZ 12', 'image_path': '/images/branches/featured-mbz-12.webp', 'is_featured': True},
    {'sequence_number': 2, 'slug': 'madina-zayed', 'name': 'Madina Zayed', 'image_path': '/images/branches/featured-madina-zayed.webp', 'is_featured': True},
    {'sequence_number': 3, 'slug': 'al-ain', 'name': 'Al Ain', 'image_path': '/images/branches/featured-al-ain.webp', 'is_featured': True},
    {'sequence_number': 4, 'slug': 'mussafah', 'name': 'Mussafah', 'image_path': '', 'is_featured': False},
    {'sequence_number': 5, 'slug': 'al-shahama', 'name': 'Al Shahama', 'image_path': '', 'is_featured': False},
    {'sequence_number': 6, 'slug': 'al-sila', 'name': 'Al Sila', 'image_path': '', 'is_featured': False},
    {'sequence_number': 7, 'slug': 'bada-zayed', 'name': 'Bada Zayed', 'image_path': '', 'is_featured': False},
    {'sequence_number': 8, 'slug': 'al-falah', 'name': 'Al Falah', 'image_path': '', 'is_featured': False},
    {'sequence_number': 9, 'slug': 'baniyas', 'name': 'Baniyas', 'image_path': '', 'is_featured': False},
    {'sequence_number': 10, 'slug': 'khalis', 'name': 'Khalis', 'image_path': '', 'is_featured': False},
    {'sequence_number': 11, 'slug': 'shabiya', 'name': 'Shabiya', 'image_path': '', 'is_featured': False},
    {'sequence_number': 12, 'slug': 'y-tower', 'name': 'Y Tower', 'image_path': '', 'is_featured': False},
    {'sequence_number': 13, 'slug': 'al-meeda', 'name': 'Al Meeda', 'image_path': '', 'is_featured': False},
    {'sequence_number': 14, 'slug': 'al-wahdah', 'name': 'Al Wahdah', 'image_path': '', 'is_featured': False},
    {'sequence_number': 15, 'slug': 'zayani', 'name': 'Zayani', 'image_path': '', 'is_featured': False},
    {'sequence_number': 16, 'slug': 'al-zahiyah', 'name': 'Al Zahiyah', 'image_path': '/images/branches/featured-al-zahiyah.webp', 'is_featured': True},
    {'sequence_number': 17, 'slug': 'khalidiya', 'name': 'Khalidiya', 'image_path': '/images/branches/featured-khalidiya.webp', 'is_featured': True},
]


class Command(BaseCommand):
    help = 'Idempotently seed all 17 canonical Takhlees UAE branches.'

    def handle(self, *args, **options) -> None:
        created_count = 0
        updated_count = 0

        for item in CANONICAL_BRANCHES:
            _, created = Branch.objects.get_or_create(
                slug=item['slug'],
                defaults={
                    'name': item['name'],
                    'sequence_number': item['sequence_number'],
                    'country': Branch.CountryChoices.UAE,
                    'location_label': 'Takhlees Branch',
                    'image_path': item['image_path'],
                    'google_maps_url': _maps_url(item['name']),
                    'services': DEFAULT_SERVICES,
                    'is_featured': item['is_featured'],
                    'is_active': True,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Branches seed complete: {created_count} created, {updated_count} already present.'
            )
        )
