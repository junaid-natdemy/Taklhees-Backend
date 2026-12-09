"""Idempotent management command to seed Takhlees Gallery categories and verified photos."""

from django.core.management.base import BaseCommand
from apps.gallery.models import GalleryCategory, GalleryItem


CATEGORIES = [
    {
        'sequence_number': 1,
        'slug': 'team',
        'title': 'Our Team',
        'description': 'Leadership portraits, advisory specialists and team collaboration across the UAE.',
    },
    {
        'sequence_number': 2,
        'slug': 'events',
        'title': 'Programmes & Events',
        'description': 'Academy training sessions, certification workshops and corporate briefings.',
    },
    {
        'sequence_number': 3,
        'slug': 'achievements',
        'title': 'Achievements',
        'description': 'UAE branch expansion, architectural service centers and corporate milestones.',
    },
    {
        'sequence_number': 4,
        'slug': 'clients',
        'title': 'Happy Clients',
        'description': 'Executive consultations, documentation signings and valued enterprise partnerships.',
    },
]

GALLERY_ITEMS = [
    ('gallery-uae-consultation', '/images/consultation/uae-consultation.webp', 'Takhlees corporate advisors consulting with business founders in the Abu Dhabi office', 'Executive Client Consultation', 'clients', '50% 35%'),
    ('gallery-milestone-2015', '/images/about/journey-2015-growth.webp', 'Takhlees Business leadership and corporate team milestone across the UAE', 'UAE Expansion & Team Growth', 'achievements', '50% 40%'),
    ('gallery-al-ain-branch', '/images/branches/featured-al-ain.webp', 'Takhlees Al Ain Branch architectural pavilion and client reception interior', 'Al Ain Service Center', 'achievements', '50% 50%'),
    ('gallery-academy-training', '/images/classroom-training.webp', 'Takhlees Career Academy classroom training and UAE PRO certification workshop', 'Career Academy & Training', 'events', '50% 35%'),
    ('gallery-partner-briefing', '/images/driftwall/meeting-partners.webp', 'Government relations and corporate partner briefing session at Takhlees', 'Government & Partner Briefing', 'clients', '50% 40%'),
    ('gallery-mbz-branch', '/images/branches/featured-mbz-12.webp', 'Takhlees MBZ 12 Abu Dhabi corporate typing and PRO center exterior', 'MBZ 12 Abu Dhabi Center', 'achievements', '50% 50%'),
    ('gallery-milestone-2020', '/images/about/journey-2020-reach.webp', 'Corporate conference and enterprise documentation showcase in the UAE', 'Corporate Milestones Across Emirates', 'events', '50% 45%'),
    ('gallery-leadership-ramshad', '/images/leadership/ramshad-ashraf.webp', 'Ramshad Ashraf, Takhlees Business leadership portrait', 'Leadership Portrait — Ramshad Ashraf', 'team', '50% 18%'),
    ('gallery-al-zahiyah-branch', '/images/branches/featured-al-zahiyah.webp', 'Takhlees Al Zahiyah executive branch lounge and documentation desk', 'Al Zahiyah Executive Center', 'achievements', '50% 50%'),
    ('gallery-leadership-sadique', '/images/leadership/sadique-manalaya.webp', 'Sadique Manalaya, Takhlees Business executive leadership portrait', 'Leadership Portrait — Sadique Manalaya', 'team', '50% 18%'),
    ('gallery-khalidiya-branch', '/images/branches/featured-khalidiya.webp', 'Takhlees Khalidiya Abu Dhabi branch reception and client service hall', 'Khalidiya Branch Center', 'achievements', '50% 50%'),
    ('gallery-madina-zayed-branch', '/images/branches/featured-madina-zayed.webp', 'Takhlees Madina Zayed service center facade and entrance', 'Madina Zayed Center', 'achievements', '50% 50%'),
    ('gallery-team-consultation', '/images/driftwall/team-consultation.webp', 'Takhlees advisory team collaborating during a client case review', 'Advisory Team Collaboration', 'team', '50% 35%'),
    ('gallery-business-handshake', '/images/driftwall/business-handshake.webp', 'Corporate client partnership handshake at Takhlees Business', 'Client Partnership & Trust', 'clients', '50% 35%'),
    ('gallery-document-signing', '/images/driftwall/document-signing.webp', 'Corporate licensing and attestation document signing session', 'Corporate Documentation Signing', 'clients', '50% 45%'),
    ('gallery-pro-service', '/images/services/pro-service.webp', 'Government PRO and corporate document processing service session', 'PRO & Government Desk', 'events', '50% 40%'),
    ('gallery-journey-2010', '/images/about/journey-2010-beginning.webp', 'Early foundation milestone of Takhlees Business in Abu Dhabi', 'Early UAE Foundation', 'achievements', '50% 45%'),
    ('gallery-journey-today', '/images/about/journey-today-partner.webp', 'Takhlees Business enterprise client consultation in modern UAE office', 'Enterprise Advisory Partner', 'clients', '50% 35%'),
    ('gallery-corporate-towers', '/images/driftwall/corporate-towers.webp', 'UAE commercial towers serving Takhlees corporate clients', 'UAE Commercial Skyline', 'achievements', '50% 50%'),
    ('gallery-staff-impact', '/images/impact/staff.webp', 'Takhlees Business service specialists and operational team', 'Takhlees Service Specialists', 'team', '50% 30%'),
    ('gallery-impact-branches', '/images/impact/branches.webp', 'Takhlees UAE branch network service counter and client reception', 'UAE Branch Network', 'achievements', '50% 45%'),
    ('gallery-impact-collaborations', '/images/impact/collaborations.webp', 'Corporate and institutional collaboration across the Emirates', 'Institutional Collaborations', 'events', '50% 40%'),
    ('gallery-impact-customers', '/images/impact/customers.webp', 'Takhlees Business client advisory desk serving corporate founders', 'Dedicated Client Support', 'clients', '50% 35%'),
    ('gallery-impact-visas', '/images/impact/visas.webp', 'UAE visa processing and corporate immigration documentation desk', 'Visa & Immigration Desk', 'events', '50% 45%'),
    ('gallery-service-doh', '/images/services/doh-licensing.webp', 'Healthcare licensing and regulatory compliance consultation in Abu Dhabi', 'Regulatory Licensing Support', 'events', '50% 40%'),
    ('gallery-service-family-visa', '/images/services/family-visa.webp', 'Family residency and UAE documentation assistance at Takhlees', 'Residency & Family Services', 'clients', '50% 35%'),
    ('gallery-service-vat', '/images/services/vat-filing.webp', 'Corporate tax and VAT compliance advisory session in the UAE', 'Corporate Tax Advisory', 'clients', '50% 40%'),
    ('gallery-skyline-sunset', '/images/driftwall/skyline-sunset.webp', 'Golden-hour UAE business district skyline view', 'Emirates Business Horizon', 'achievements', '50% 50%'),
    ('gallery-highway-night', '/images/driftwall/dubai-highway-night.webp', 'Illuminated UAE commercial corridor at night', 'UAE Commercial Corridor', 'achievements', '50% 50%'),
    ('gallery-construction-crane', '/images/driftwall/construction-crane.webp', 'UAE infrastructure and enterprise development skyline', 'Emirates Growth & Development', 'achievements', '50% 45%'),
]


class Command(BaseCommand):
    help = 'Seed Takhlees Gallery categories and verified exhibition photographs.'

    def handle(self, *args, **options):
        cat_map = {}
        for cat in CATEGORIES:
            obj, _ = GalleryCategory.objects.update_or_create(
                slug=cat['slug'],
                defaults={
                    'sequence_number': cat['sequence_number'],
                    'title': cat['title'],
                    'description': cat['description'],
                    'is_active': True,
                },
            )
            cat_map[obj.slug] = obj

        created_count = 0
        for idx, (slug, image_url, alt_text, title, cat_slug, obj_pos) in enumerate(
            GALLERY_ITEMS, start=1
        ):
            _, created = GalleryItem.objects.update_or_create(
                slug=slug,
                defaults={
                    'category': cat_map[cat_slug],
                    'sequence_number': idx,
                    'title': title,
                    'alt_text': alt_text,
                    'image_url': image_url,
                    'object_position': obj_pos,
                    'is_featured': idx <= 8,
                    'is_published': True,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {len(cat_map)} gallery categories and {len(GALLERY_ITEMS)} items ({created_count} created).'
            )
        )
