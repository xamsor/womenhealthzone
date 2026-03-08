"""
Restructure Wagtail page tree to match original WP URL structure.

Original WP URLs: /{category-prefix}/{post-slug}/
Current Wagtail:  /blog/{post-slug}/

After this command:
  /general-health/{slug}/
  /disorders/{slug}/
  /editorials/{slug}/
  /features/{slug}/
  /celeb-health/{slug}/

Usage:
    python manage.py restructure_url_tree --mapping /tmp/slug_to_prefix.json
"""

import json

from django.core.management.base import BaseCommand, CommandError

from blog.models import BlogIndexPage, BlogPage, SectionPage
from home.models import HomePage
from wagtail.models import Page, Site


SECTION_TITLES = {
    "general-health": "General Health",
    "disorders": "Disorders",
    "editorials": "Editorials",
    "features": "Features",
    "celeb-health": "Celebrity Health",
}


class Command(BaseCommand):
    help = "Move blog posts from /blog/{slug}/ to /{category}/{slug}/"

    def add_arguments(self, parser):
        parser.add_argument(
            "--mapping",
            required=True,
            help="Path to JSON file: {slug: category_prefix}",
        )
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        with open(options["mapping"]) as f:
            slug_to_prefix = json.load(f)

        home = HomePage.objects.live().first()
        if not home:
            raise CommandError("No HomePage found.")

        self.stdout.write(f"HomePage: {home.title} (id={home.id})")

        # Create or find section pages
        sections = {}
        for prefix, title in SECTION_TITLES.items():
            existing = SectionPage.objects.filter(slug=prefix).first()
            if existing:
                sections[prefix] = existing
                self.stdout.write(f"  Found section: /{prefix}/")
            elif not dry_run:
                section = SectionPage(title=title, slug=prefix)
                home.add_child(instance=section)
                section.save_revision().publish()
                sections[prefix] = section
                self.stdout.write(self.style.SUCCESS(f"  Created section: /{prefix}/"))
            else:
                self.stdout.write(f"  Would create section: /{prefix}/")

        # Move each blog post to its section
        moved = 0
        skipped = 0
        unknown = 0

        for page in BlogPage.objects.all():
            prefix = slug_to_prefix.get(page.slug)
            if not prefix:
                self.stdout.write(
                    self.style.WARNING(f"  No prefix for slug '{page.slug}' - skipping")
                )
                unknown += 1
                continue

            if dry_run:
                self.stdout.write(f"  Would move: /{prefix}/{page.slug}/")
                moved += 1
                continue

            section = sections.get(prefix)
            if not section:
                self.stdout.write(
                    self.style.WARNING(f"  Section '{prefix}' not available - skipping '{page.slug}'")
                )
                skipped += 1
                continue

            # Only move if not already under the right section
            if page.get_parent().id == section.id:
                skipped += 1
                continue

            page.move(section, pos="last-child")
            moved += 1
            self.stdout.write(f"  Moved: /{prefix}/{page.slug}/")

        self.stdout.write("")
        self.stdout.write(f"Moved: {moved}, Skipped: {skipped}, Unknown: {unknown}")
        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run - no changes made."))
