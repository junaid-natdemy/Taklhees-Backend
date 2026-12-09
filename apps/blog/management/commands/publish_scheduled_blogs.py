"""Management command to publish any scheduled blog posts that have reached their target time."""

from django.core.management.base import BaseCommand
from apps.blog.models import publish_due_scheduled_posts


class Command(BaseCommand):
    help = 'Promote scheduled blog posts whose scheduled_for timestamp is due.'

    def handle(self, *args, **options):
        count = publish_due_scheduled_posts()
        self.stdout.write(
            self.style.SUCCESS(f'Published {count} due scheduled blog post(s).')
        )
