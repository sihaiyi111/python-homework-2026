"""Import the six user-provided portfolio descriptions as editable blog posts."""
import re
from html.parser import HTMLParser
from pathlib import Path
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from blogs.models import BlogPost

class Command(BaseCommand):
    help = 'Import the six original project descriptions once; existing blog articles are preserved.'
    def add_arguments(self, parser):
        parser.add_argument('--owner', required=True)
    @transaction.atomic
    def handle(self, *args, **options):
        try:
            owner = get_user_model().objects.get(username=options['owner'])
        except get_user_model().DoesNotExist:
            raise CommandError('Create the owner account first.')
        import json
        articles = json.loads(Path(__file__).with_name('portfolio.json').read_text(encoding='utf-8'))
        demos = {'aeria': 'http://123.57.68.156/', 'clip': 'http://123.57.68.156:8001/'}
        covers = {'aeria': 'assets/projects/aeria-rain.jpg', 'pixel': 'assets/projects/pixel-morph-demo.jpg'}
        for key, article in articles.items():
            post, created = BlogPost.objects.get_or_create(owner=owner, title=article['title'], defaults={**article, 'category': 'project', 'demo_url': demos.get(key, ''), 'cover_image': covers.get(key, '')})
            self.stdout.write(('Imported: ' if created else 'Kept existing: ') + post.title)
