from django.contrib.sitemaps import Sitemap
from wagtail.models import Page


class WagtailPagesSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.5

    def items(self):
        pages = Page.objects.live().public().filter(depth__gte=2).specific().order_by("path")
        return [p for p in pages if p.url is not None]

    def location(self, obj):
        return obj.url

    def lastmod(self, obj):
        return obj.last_published_at
