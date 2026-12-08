"""Management command to seed the 22 canonical Takhlees UAE branches."""

from urllib.parse import quote_plus
from django.core.management.base import BaseCommand
from apps.branches.models import Branch


def _maps_url(query: str) -> str:
    return f'https://www.google.com/maps/search/?api=1&query={quote_plus(query)}'


DEFAULT_SERVICES = [
    {'id': 'business-setup', 'title': 'Business Setup', 'href': '/ae/services#business-setup', 'icon': 'building'},
    {'id': 'pro-services', 'title': 'PRO Services', 'href': '/ae/services#pro-services', 'icon': 'file-text'},
    {'id': 'document-clearing', 'title': 'Document Clearing', 'href': '/ae/services#visas', 'icon': 'layers'},
    {'id': 'government-transactions', 'title': 'Government Transactions', 'href': '/ae/services#certifications', 'icon': 'landmark'},
]

CANONICAL_BRANCHES = [
    {
        'sequence_number': 1,
        'slug': 'mbz-12',
        'name': 'MBZ 12',
        'location_label': 'Mohamed Bin Zayed City, Abu Dhabi',
        'phone': '0501026119',
        'email': 'mbz12@takhleesbusiness.com',
        'address': 'ME12, Mohamed Bin Zayed City, Abu Dhabi',
        'image_path': '/images/branches/featured-mbz-12.webp',
        'is_featured': True,
    },
    {
        'sequence_number': 2,
        'slug': 'madina-zayed',
        'name': 'Madina Zayed',
        'location_label': 'Al Danah, Abu Dhabi',
        'phone': '0505537330',
        'email': 'mzayed@takhleesbusiness.com',
        'address': 'Al Falah St, Al Danah, Zone 1, Abu Dhabi',
        'image_path': '/images/branches/featured-madina-zayed.webp',
        'is_featured': True,
    },
    {
        'sequence_number': 3,
        'slug': 'al-ain',
        'name': 'Al Ain',
        'location_label': 'Al Ain Central District',
        'phone': '0569978782',
        'email': 'alain@thakhlees.com',
        'address': 'Al Ain Town Square, Central District, Hai Al Salama, Al Ain',
        'image_path': '/images/branches/featured-al-ain.webp',
        'is_featured': True,
    },
    {
        'sequence_number': 4,
        'slug': 'takhlees-business-consultancy',
        'name': 'Takhlees Business Consultancy (Abu Dhabi)',
        'location_label': 'Abu Dhabi Corporate HQ',
        'phone': '+971 56 909 0021',
        'email': 'Info@takhleesbusiness.com',
        'address': 'Office M03, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 5,
        'slug': 'al-shahama',
        'name': 'Al Shahama',
        'location_label': 'Al Shahama, Abu Dhabi',
        'phone': '0503590595',
        'email': 'shahama@takhleesbusiness.com',
        'address': 'Al Rahbah, Al Shahamah New, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 6,
        'slug': 'al-sila',
        'name': 'Al Sila',
        'location_label': 'Al Sila, Al Dhafra Region',
        'phone': '0501311886',
        'email': 'sila@takhleesbusiness.com',
        'address': "Al Ma'rouf St, Al Sila', Abu Dhabi",
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 7,
        'slug': 'bada-zayed',
        'name': 'Bada Zayed',
        'location_label': 'Madinat Zayed, Al Dhafra',
        'phone': '0502274218',
        'email': 'bdz@thakhlees.com',
        'address': '218 Ad Dhafra Rd, Madinat Zayed, MZE16, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 8,
        'slug': 'al-falah',
        'name': 'Al Falah',
        'location_label': 'Al Falah St, Abu Dhabi',
        'phone': '0564941200',
        'email': 'alfalah@thakhlees.com',
        'address': 'Al Falah St, near Parco Supermarket, Al Danah, Zone 1, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 9,
        'slug': 'baniyas',
        'name': 'Baniyas',
        'location_label': 'Baniyas East, Abu Dhabi',
        'phone': '0568011757',
        'email': 'baniyas@thakhlees.com',
        'address': 'Al Qadah St, Baniyas East, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 10,
        'slug': 'khalis',
        'name': 'Khalis',
        'location_label': "Al Sa'adah, Abu Dhabi",
        'phone': '0501201818',
        'email': 'khalis@thakhlees.com',
        'address': "Shop No. 6, Al Hilal Building, 57 Mana Bin Saeed Al Otaiba St, Al Sa'adah, Zone 1, Abu Dhabi",
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 11,
        'slug': 'shabiya',
        'name': 'Shabiya',
        'location_label': 'Shabiya ME11, MBZ City',
        'phone': '0563246707',
        'email': 'mbz@thakhlees.com',
        'address': '20th St, ME11, Mohamed Bin Zayed City, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 12,
        'slug': 'y-tower',
        'name': 'Y Tower',
        'location_label': 'ADNEC Area, Al Rawdah, Abu Dhabi',
        'phone': '0506481261',
        'email': 'ytower@thakhlees.com',
        'address': 'Y Tower, near ADNEC Centre, Az Zumurrud St, Al Rawdah, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 13,
        'slug': 'al-meeda',
        'name': 'Al Meeda',
        'location_label': 'Muroor, Abu Dhabi',
        'phone': '0506481463',
        'email': 'almeedats@thakhlees.com',
        'address': "Muroor Branch, Al Sa'adah, Zone 1, Abu Dhabi",
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 14,
        'slug': 'al-wahdah',
        'name': 'Al Wahdah',
        'location_label': 'Al Wahda Mall, Abu Dhabi',
        'phone': '0569976914',
        'email': 'alwahda@thakhlees.com',
        'address': "Al Wahda Mall, 1 Hazza' Bin Zayed The First St, Al Nahyan, Zone 1, Abu Dhabi",
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 15,
        'slug': 'zayani',
        'name': 'Zayani',
        'location_label': 'Salam Street, Abu Dhabi',
        'phone': '0562160423',
        'email': 'salamstreet@thakhlees.com',
        'address': 'Al Araf St, near Russian Embassy, Al Danah, Zone 1, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 16,
        'slug': 'al-zahiyah',
        'name': 'Al Zahiyah',
        'location_label': 'Al Zahiyah (TCA), Abu Dhabi',
        'phone': '0569976895',
        'email': 'alzahiyah@thakhlees.com',
        'address': 'Al Zahiyah St, E16 01, Abu Dhabi',
        'image_path': '/images/branches/featured-al-zahiyah.webp',
        'is_featured': True,
    },
    {
        'sequence_number': 17,
        'slug': 'khalidiya',
        'name': 'Khalidiya',
        'location_label': 'Khalidiya, Abu Dhabi',
        'phone': '0509976134',
        'email': 'khalidiya@thakhlees.com',
        'address': 'Suez St, Al Hisn, W4, Abu Dhabi',
        'image_path': '/images/branches/featured-khalidiya.webp',
        'is_featured': True,
    },
    {
        'sequence_number': 18,
        'slug': 'al-dhafra-mall',
        'name': 'Al Dhafra Mall',
        'location_label': 'Al Dhafra Mall, Madinat Zayed',
        'phone': '+971 50 102 1679',
        'email': 'aldhafra@takhleesbusiness.com',
        'address': 'Al Dhafra Mall, Madinat Zayed, MZW13, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 19,
        'slug': 'khaleefa-street',
        'name': 'Khaleefa Street',
        'location_label': 'Khalifa Street, Abu Dhabi',
        'phone': '+971 50 539 2756',
        'email': 'khaleefastreet@takhleesbusiness.com',
        'address': 'Khalifa Street, Al Danah, Zone 1, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 20,
        'slug': 'fujairah',
        'name': 'Fujairah',
        'location_label': 'Fujairah, UAE',
        'phone': '+971 58 607 6450',
        'email': 'fujairah@takhleesbusiness.com',
        'address': 'Fujairah, UAE',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 21,
        'slug': 'asharij',
        'name': 'Asharij (Al Ain)',
        'location_label': 'Asharij, Al Ain',
        'phone': '+971 56 216 0470',
        'email': 'asharij@takhleesbusiness.com',
        'address': 'Asharij, Bida Bin Ammar, Al Ain',
        'image_path': '',
        'is_featured': False,
    },
    {
        'sequence_number': 22,
        'slug': 'mussafah',
        'name': 'Mussafah',
        'location_label': 'Mussafah M-10, Abu Dhabi',
        'phone': '+971 56 909 0021',
        'email': 'Info@takhleesbusiness.com',
        'address': 'Mussafah Industrial Area M-10, Abu Dhabi',
        'image_path': '',
        'is_featured': False,
    },
]


class Command(BaseCommand):
    help = 'Idempotently seed all 22 canonical Takhlees UAE branches with verified contact info.'

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            '--sync-contact',
            action='store_true',
            help='Synchronize phone, email, address, sequence, and location_label on existing canonical branches.',
        )

    def handle(self, *args, **options) -> None:
        sync_contact = options['sync_contact']
        created_count = 0
        updated_count = 0

        for item in CANONICAL_BRANCHES:
            branch, created = Branch.objects.get_or_create(
                slug=item['slug'],
                defaults={
                    'name': item['name'],
                    'sequence_number': item['sequence_number'],
                    'country': Branch.CountryChoices.UAE,
                    'location_label': item['location_label'],
                    'phone': item['phone'],
                    'email': item['email'],
                    'address': item['address'],
                    'image_path': item['image_path'],
                    'google_maps_url': _maps_url(f"Takhlees {item['name']} {item['address']}"),
                    'services': DEFAULT_SERVICES,
                    'is_featured': item['is_featured'],
                    'is_active': True,
                },
            )
            if created:
                created_count += 1
                continue

            if sync_contact:
                branch.name = item['name']
                branch.sequence_number = item['sequence_number']
                branch.location_label = item['location_label']
                branch.phone = item['phone']
                branch.email = item['email']
                branch.address = item['address']
                if not branch.google_maps_url:
                    branch.google_maps_url = _maps_url(f"Takhlees {item['name']} {item['address']}")
                branch.save()
                updated_count += 1
            else:
                changed = False
                if not branch.phone and item['phone']:
                    branch.phone = item['phone']
                    changed = True
                if not branch.email and item['email']:
                    branch.email = item['email']
                    changed = True
                if not branch.address and item['address']:
                    branch.address = item['address']
                    changed = True
                if branch.location_label == 'Takhlees Branch' and item['location_label']:
                    branch.location_label = item['location_label']
                    changed = True
                if changed:
                    branch.save()
                    updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Branches seed complete: {created_count} created, {updated_count} updated.'
            )
        )
