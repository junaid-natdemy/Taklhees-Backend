"""Seed initial Trust & Recognition categories and starter certificates."""

from django.core.management.base import BaseCommand
from apps.trust.models import TrustCategory, TrustDocument

SEED_CATEGORIES = [
    {
        'slug': 'certifications',
        'label': 'Certifications',
        'display_order': 1,
        'documents': [
            {
                'title': 'Service Excellence Certification',
                'badge_label': 'Verified Certificate',
                'issuer': 'UAE Corporate Services Desk',
                'description': 'Validates structured operational compliance for mainland and free zone business setup and corporate PRO workflows.',
                'issue_date': '01 Jan 2026',
                'valid_until': '31 Dec 2026',
                'ref_no': 'TK-CS-001',
            },
            {
                'title': 'Quality Management Standard',
                'badge_label': 'Quality Assured',
                'issuer': 'Standards Review Authority',
                'description': 'Demonstrates consistent turnaround benchmarks and document verification controls across all service desks.',
                'issue_date': '15 Feb 2026',
                'valid_until': '31 Dec 2026',
                'ref_no': 'TK-QA-002',
            },
        ],
    },
    {
        'slug': 'partnerships',
        'label': 'Partnerships',
        'display_order': 2,
        'documents': [
            {
                'title': 'Government Liaison Charter',
                'badge_label': 'Official Alliance',
                'issuer': 'UAE Service Network',
                'description': 'Represents coordinated liaison workflows for immigration, labour, and corporate licensing submissions.',
                'issue_date': '10 Jan 2026',
                'valid_until': '31 Dec 2026',
                'ref_no': 'TK-PR-011',
            },
        ],
    },
    {
        'slug': 'recognition',
        'label': 'Recognition',
        'display_order': 3,
        'documents': [
            {
                'title': 'Corporate Service Recognition',
                'badge_label': 'Industry Award',
                'issuer': 'Emirates Business Forum',
                'description': 'Recognizes multi-branch responsiveness and transparent regulatory guidance for investors across the UAE.',
                'issue_date': '05 Mar 2026',
                'valid_until': '31 Dec 2026',
                'ref_no': 'TK-RC-021',
            },
        ],
    },
    {
        'slug': 'client-trust',
        'label': 'Client Trust',
        'display_order': 4,
        'documents': [
            {
                'title': 'Client Confidentiality Pledge',
                'badge_label': 'Verified Charter',
                'issuer': 'Takhlees Governance Board',
                'description': 'Formal commitment to strict document custody, transparent fee schedules, and dedicated account handling.',
                'issue_date': '01 Jan 2026',
                'valid_until': 'Ongoing',
                'ref_no': 'TK-CT-031',
            },
        ],
    },
]


class Command(BaseCommand):
    help = 'Seed initial Trust & Recognition categories and starter certificates.'

    def handle(self, *args, **options):
        created_cats = 0
        created_docs = 0

        for cat_data in SEED_CATEGORIES:
            cat, cat_created = TrustCategory.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'label': cat_data['label'],
                    'display_order': cat_data['display_order'],
                    'is_active': True,
                },
            )
            if cat_created:
                created_cats += 1

            for idx, doc_data in enumerate(cat_data['documents'], start=1):
                _, doc_created = TrustDocument.objects.get_or_create(
                    category=cat,
                    ref_no=doc_data['ref_no'],
                    defaults={
                        'title': doc_data['title'],
                        'badge_label': doc_data['badge_label'],
                        'issuer': doc_data['issuer'],
                        'description': doc_data['description'],
                        'issue_date': doc_data['issue_date'],
                        'valid_until': doc_data['valid_until'],
                        'display_order': idx,
                        'is_active': True,
                    },
                )
                if doc_created:
                    created_docs += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Trust seed complete: {created_cats} categories created, {created_docs} documents created.'
            )
        )
