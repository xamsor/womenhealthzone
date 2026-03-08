"""
Import blog posts from a JSON file into the WHZ Wagtail site.

Usage:
    python manage.py import_whz_content --posts /path/to/posts.json

JSON format expected:
[
    {
        "title": "Post Title",
        "slug": "post-slug",
        "date": "2024-01-15",
        "excerpt": "Short description...",
        "categories": ["Category Name", "Another Category"],
        "body_html": "<p>Full HTML content...</p>"
    },
    ...
]
"""

import json
from datetime import date

from django.core.management.base import BaseCommand, CommandError
from wagtail.models import Page

from blog.models import BlogCategory, BlogIndexPage, BlogPage


class Command(BaseCommand):
    help = "Import blog posts from a JSON file"

    def add_arguments(self, parser):
        parser.add_argument(
            "--posts",
            type=str,
            required=True,
            help="Path to JSON file containing posts",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be imported without making changes",
        )

    def handle(self, *args, **options):
        posts_file = options["posts"]
        dry_run = options["dry_run"]

        try:
            with open(posts_file, "r", encoding="utf-8") as f:
                posts_data = json.load(f)
        except FileNotFoundError:
            raise CommandError(f"File not found: {posts_file}")
        except json.JSONDecodeError as e:
            raise CommandError(f"Invalid JSON in {posts_file}: {e}")

        # Find the BlogIndexPage
        try:
            blog_index = BlogIndexPage.objects.live().first()
        except BlogIndexPage.DoesNotExist:
            raise CommandError(
                "No BlogIndexPage found. Create one in the Wagtail admin first."
            )

        if not blog_index:
            raise CommandError(
                "No BlogIndexPage found. Create one in the Wagtail admin first."
            )

        self.stdout.write(f"Found blog index: {blog_index.title} (id={blog_index.id})")
        self.stdout.write(f"Processing {len(posts_data)} posts...")

        created = 0
        skipped = 0
        errors = 0

        for i, post_data in enumerate(posts_data, 1):
            title = post_data.get("title", "").strip()
            slug = post_data.get("slug", "").strip()
            date_str = post_data.get("date", "")
            excerpt = post_data.get("excerpt", "")
            categories_names = post_data.get("categories", [])
            body_html = post_data.get("body_html", "")

            if not title or not slug:
                self.stdout.write(
                    self.style.WARNING(f"  [{i}] Skipping: missing title or slug")
                )
                errors += 1
                continue

            # Check if already exists
            if BlogPage.objects.filter(slug=slug).exists():
                self.stdout.write(f"  [{i}] Skipping (already exists): {slug}")
                skipped += 1
                continue

            # Parse date
            try:
                post_date = date.fromisoformat(date_str) if date_str else date.today()
            except ValueError:
                self.stdout.write(
                    self.style.WARNING(
                        f"  [{i}] Invalid date '{date_str}' for '{slug}', using today"
                    )
                )
                post_date = date.today()

            if dry_run:
                self.stdout.write(
                    f"  [{i}] Would create: '{title}' (slug={slug}, date={post_date})"
                )
                created += 1
                continue

            # Resolve or create categories
            category_objects = []
            for cat_name in categories_names:
                cat_slug = cat_name.lower().replace(" ", "-").replace("/", "-")
                cat, _ = BlogCategory.objects.get_or_create(
                    slug=cat_slug,
                    defaults={"name": cat_name},
                )
                category_objects.append(cat)

            # Build StreamField body from HTML
            body_value = [{"type": "html", "value": body_html}] if body_html else []

            # Create the page
            try:
                page = BlogPage(
                    title=title,
                    slug=slug,
                    date=post_date,
                    excerpt=excerpt,
                    body=json.dumps(body_value),
                )
                blog_index.add_child(instance=page)
                page.save_revision().publish()

                if category_objects:
                    page.categories.set(category_objects)
                    page.save()

                self.stdout.write(
                    self.style.SUCCESS(f"  [{i}] Created: '{title}' (slug={slug})")
                )
                created += 1

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"  [{i}] Error creating '{slug}': {e}")
                )
                errors += 1

        self.stdout.write("")
        self.stdout.write(f"Done. Created: {created}, Skipped: {skipped}, Errors: {errors}")
        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run - no changes were made."))
