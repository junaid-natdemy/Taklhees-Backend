"""Idempotent management command to seed Takhlees Blog categories and full structured articles."""

import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from apps.blog.models import BlogCategory, BlogPost


class Command(BaseCommand):
    help = 'Seed Takhlees Blog categories and full structured UAE corporate articles.'

    def handle(self, *args, **options):
        data_path = Path(__file__).resolve().parent / 'seed_blog_data.json'
        articles = json.loads(data_path.read_text(encoding='utf-8'))

        cat_map = {}
        cat_seq = 1
        for item in articles:
            cat_name = item.get('category', 'Business Setup')
            cat_slug = slugify(cat_name)[:80]
            if cat_slug not in cat_map:
                cat_obj, _ = BlogCategory.objects.update_or_create(
                    slug=cat_slug,
                    defaults={
                        'sequence_number': cat_seq,
                        'name': cat_name,
                        'icon_name': item.get('categoryIcon', 'file'),
                        'is_active': True,
                    },
                )
                cat_map[cat_slug] = cat_obj
                cat_seq += 1

        created_count = 0
        for idx, item in enumerate(articles, start=1):
            cat_slug = slugify(item.get('category', 'Business Setup'))[:80]
            author = item.get('author') or {}
            _, created = BlogPost.objects.update_or_create(
                slug=item['slug'],
                defaults={
                    'category': cat_map[cat_slug],
                    'sequence_number': idx,
                    'title': item['title'],
                    'excerpt': item['excerpt'],
                    'cover_image_url': item.get('image', ''),
                    'cover_image_alt': item.get('imageAlt', item['title']),
                    'published_at': item.get('publishedAt', '2026-06-01'),
                    'reading_time_minutes': item.get('readingTimeMinutes', 5),
                    'author_name': author.get('name', 'Takhlees Corporate Setup Team'),
                    'author_role': author.get('role', 'Business Formation Specialists'),
                    'author_type': author.get('type', 'organization'),
                    'author_bio': author.get('bio', ''),
                    'overview_heading': item.get('overviewHeading', ''),
                    'introduction': item.get('introduction', item.get('content', [])),
                    'quick_facts': item.get('quickFacts', []),
                    'key_takeaway': item.get('keyTakeaway') or {},
                    'sections': item.get('sections', []),
                    'blocks': item.get('blocks', []),
                    'conclusion_heading': item.get('conclusionHeading', ''),
                    'conclusion_content': item.get('conclusionContent', ''),
                    'key_takeaways': item.get('keyTakeaways', []),
                    'is_featured': idx <= 3,
                    'is_published': True,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {len(cat_map)} blog categories and {len(articles)} articles ({created_count} created).'
            )
        )
