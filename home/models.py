from wagtail.models import Page


class HomePage(Page):
    """Root page for the womenhealthzone.com site."""

    subpage_types = [
        "blog.BlogIndexPage",
        "blog.SectionPage",
        "tools.ToolIndexPage",
    ]

    def get_context(self, request):
        context = super().get_context(request)
        from blog.models import BlogPage

        context["featured_posts"] = BlogPage.objects.live().order_by("-date")[:6]
        return context

    class Meta:
        verbose_name = "homepage"
