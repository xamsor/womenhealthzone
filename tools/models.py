from django.db import models

from wagtail.models import Page
from wagtail.admin.panels import FieldPanel


TOOL_CHOICES = [
    ("bmi", "BMI Calculator"),
    ("ideal_weight", "Ideal Weight Calculator"),
    ("waist_hip", "Waist-to-Hip Ratio Calculator"),
    ("ovulation", "Ovulation Calculator"),
    ("conception", "Conception Calculator"),
    ("period", "Period Calculator"),
]


class ToolIndexPage(Page):
    """Lists all health calculators (/tools/)."""

    subpage_types = ["tools.ToolPage"]
    parent_page_types = ["home.HomePage"]
    max_count = 1

    def get_context(self, request):
        context = super().get_context(request)
        context["tools"] = ToolPage.objects.live().order_by("title")
        return context

    class Meta:
        verbose_name = "tool index page"


class ToolPage(Page):
    """Individual health calculator page."""

    tool_type = models.CharField(max_length=20, choices=TOOL_CHOICES)
    description = models.TextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("tool_type"),
        FieldPanel("description"),
    ]

    parent_page_types = ["tools.ToolIndexPage"]

    def get_context(self, request):
        context = super().get_context(request)
        context["tool_type"] = self.tool_type
        from blog.models import BlogPage
        context["related_posts"] = BlogPage.objects.live().order_by("-date")[:3]
        return context

    class Meta:
        verbose_name = "tool page"
