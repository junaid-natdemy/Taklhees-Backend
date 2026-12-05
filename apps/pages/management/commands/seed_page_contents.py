"""Management command to seed all 8 CMS pages and sections with factory defaults."""

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.pages.models import PageContent, PageSection
from apps.pages.schemas import PAGE_SCHEMAS, get_default_content


class Command(BaseCommand):
    help = 'Seed all 8 Takhlees public pages and their sections into the PageContent CMS.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Overwrite existing section content with factory defaults.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        reset = options['reset']
        created_pages = 0
        created_sections = 0

        for page_schema in PAGE_SCHEMAS:
            page_obj, page_created = PageContent.objects.update_or_create(
                slug=page_schema['slug'],
                defaults={
                    'title': page_schema['title'],
                    'route': page_schema['route'],
                    'description': page_schema['description'],
                    'display_order': page_schema['display_order'],
                },
            )
            if page_created:
                created_pages += 1

            for sec_schema in page_schema['sections']:
                defaults_content = get_default_content(sec_schema)
                existing = PageSection.objects.filter(
                    page=page_obj,
                    section_key=sec_schema['section_key'],
                ).first()

                if existing:
                    existing.title = sec_schema['title']
                    existing.description = sec_schema['description']
                    existing.display_order = sec_schema['display_order']
                    if reset:
                        existing.content = defaults_content
                    existing.save()
                else:
                    PageSection.objects.create(
                        page=page_obj,
                        section_key=sec_schema['section_key'],
                        title=sec_schema['title'],
                        description=sec_schema['description'],
                        display_order=sec_schema['display_order'],
                        content=defaults_content,
                    )
                    created_sections += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded 8 pages ({created_pages} new) and {created_sections} new sections.'
            )
        )
