import json
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from blogs.models import BlogPost


class Command(BaseCommand):
    help = "Import bilingual posts and their illustrations without overwriting existing posts."

    def add_arguments(self, parser):
        parser.add_argument("--owner", required=True)

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            owner = get_user_model().objects.get(username=options["owner"])
        except get_user_model().DoesNotExist:
            raise CommandError("Create the owner account first.")

        source = Path(__file__).with_name("portfolio.json")
        articles = json.loads(source.read_text(encoding="utf-8"))
        for article in articles:
            images = set(re.findall(r"/media/(inline/[a-f0-9]{32}\.webp)", article["text"] + article["text_en"]))
            if article["uploaded_cover"]:
                images.add(article["uploaded_cover"])
            for name in images:
                if not default_storage.exists(name):
                    with (settings.BASE_DIR / "sample_images" / name).open("rb") as image:
                        default_storage.save(name, File(image))
            title = article.pop("title")
            _, created = BlogPost.objects.get_or_create(owner=owner, title=title, defaults=article)
            self.stdout.write(("Imported: " if created else "Skipped: ") + title)
