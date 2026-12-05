"""Seed the 9 canonical UAE client success stories across Columns 1–3."""

from django.core.management.base import BaseCommand
from apps.testimonials.models import Testimonial

SEED_TESTIMONIALS = [
    # Column 1 (Left ↑)
    {
        'column': 1,
        'display_order': 1,
        'name': 'Khalid Al Mansoori',
        'role': 'Managing Partner • Abu Dhabi Mainland',
        'quote': 'Takhlees handled our commercial trade license renewal and DED approvals in a single visit. Their Al Wahda Mall team kept every step transparent and effortless.',
        'avatar_path': '/images/testimonials/avatar-1.webp',
        'icon': Testimonial.IconChoices.BUILDING,
        'rating': 5,
    },
    {
        'column': 1,
        'display_order': 2,
        'name': 'Nadia Al Hashimi',
        'role': 'HR Operations Lead • Musaffah',
        'quote': 'Managing Tasheel, Tawjeeh, and employment visa clearances for 40+ staff used to take weeks. With Takhlees corporate PRO support, every file moves on schedule.',
        'avatar_path': '/images/testimonials/avatar-2.webp',
        'icon': Testimonial.IconChoices.USERS,
        'rating': 5,
    },
    {
        'column': 1,
        'display_order': 3,
        'name': 'Faisal Al Dhaheri',
        'role': 'Real Estate Investor • UAE',
        'quote': 'My 10-year UAE Golden Visa and Emirates ID biometric scheduling were completed ahead of time without a single back-and-forth trip.',
        'avatar_path': '',
        'icon': Testimonial.IconChoices.AWARD,
        'rating': 5,
    },
    # Column 2 (Middle ↓)
    {
        'column': 2,
        'display_order': 1,
        'name': 'Tariq Al Suwaidi',
        'role': 'Founder • Logistics & Trading LLC',
        'quote': 'From initial company formation to chamber attestations and labour cards, Takhlees acts like an extension of our own operations department.',
        'avatar_path': '/images/testimonials/avatar-3.webp',
        'icon': Testimonial.IconChoices.BRIEFCASE,
        'rating': 5,
    },
    {
        'column': 2,
        'display_order': 2,
        'name': 'Meera Nair',
        'role': 'Family Residency Client • Muroor Branch',
        'quote': 'Sponsoring my parents and updating our Emirates IDs felt daunting at first, but the officer at the Muroor counter guided us with genuine warmth and precision.',
        'avatar_path': '/images/testimonials/avatar-4.webp',
        'icon': Testimonial.IconChoices.SHIELD,
        'rating': 5,
    },
    {
        'column': 2,
        'display_order': 3,
        'name': 'Omar Alblooshi',
        'role': 'Corporate PRO Coordinator • Abu Dhabi',
        'quote': 'Accurate Arabic-English typing, zero typing errors on MOFAIC attestations, and proactive status updates. Easily our most reliable clearing partner.',
        'avatar_path': '',
        'icon': Testimonial.IconChoices.FILE_CHECK,
        'rating': 5,
    },
    # Column 3 (Right ↑)
    {
        'column': 3,
        'display_order': 1,
        'name': 'Daniel Carter',
        'role': 'Regional Director • Consulting Group',
        'quote': 'Setting up our Abu Dhabi branch required coordinated ICP, DED, and municipal clearances. Takhlees delivered every approval smoothly and on budget.',
        'avatar_path': '/images/testimonials/avatar-5.webp',
        'icon': Testimonial.IconChoices.GLOBE,
        'rating': 5,
    },
    {
        'column': 3,
        'display_order': 2,
        'name': 'Salma Al Mazrouei',
        'role': 'SME Owner • Healthcare Clinic',
        'quote': 'Having 20+ accessible branches across the UAE means our clinic staff can complete medical typing and visa renewals quickly near our workplace.',
        'avatar_path': '',
        'icon': Testimonial.IconChoices.LANDMARK,
        'rating': 5,
    },
    {
        'column': 3,
        'display_order': 3,
        'name': 'Rashid Al Qasimi',
        'role': 'General Manager • Engineering Services',
        'quote': 'Consistent professionalism across every visit. Whether it is an urgent quota modification or a routine license amendment, Takhlees delivers on time.',
        'avatar_path': '',
        'icon': Testimonial.IconChoices.CHECK_CIRCLE,
        'rating': 5,
    },
]


class Command(BaseCommand):
    help = 'Seed canonical Takhlees UAE client success stories into PostgreSQL.'

    def handle(self, *args, **options):
        created_count = 0
        for item in SEED_TESTIMONIALS:
            _, created = Testimonial.objects.update_or_create(
                name=item['name'],
                source=Testimonial.SourceChoices.ADMIN,
                defaults={
                    'role': item['role'],
                    'quote': item['quote'],
                    'rating': item['rating'],
                    'icon': item['icon'],
                    'avatar_path': item['avatar_path'],
                    'country': Testimonial.CountryChoices.UAE,
                    'column': item['column'],
                    'status': Testimonial.StatusChoices.APPROVED,
                    'display_order': item['display_order'],
                    'is_active': True,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {len(SEED_TESTIMONIALS)} success stories ({created_count} newly created).'
            )
        )
