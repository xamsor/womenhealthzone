from django.core.paginator import Paginator
from django.db import models
from django import forms

from modelcluster.fields import ParentalManyToManyField
from wagtail.models import Page
from wagtail.fields import StreamField
from wagtail.blocks import RichTextBlock, RawHTMLBlock
from wagtail.images.blocks import ImageChooserBlock
from wagtail.admin.panels import FieldPanel
from wagtail.snippets.models import register_snippet


@register_snippet
class BlogCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
    ]

    class Meta:
        verbose_name_plural = "blog categories"

    def __str__(self):
        return self.name


class BlogIndexPage(Page):
    """Listing page at /blog/ — queries all BlogPage objects site-wide."""

    subpage_types = []
    max_count = 1

    def get_context(self, request):
        context = super().get_context(request)
        posts = BlogPage.objects.live().order_by("-date")
        category = request.GET.get("category")
        if category:
            posts = posts.filter(categories__slug=category)
        paginator = Paginator(posts, 12)
        page_num = request.GET.get("page", 1)
        context["posts"] = paginator.get_page(page_num)
        context["categories"] = BlogCategory.objects.all()
        context["active_category"] = category
        return context

    class Meta:
        verbose_name = "blog index"


class SectionPage(Page):
    """URL section container: /general-health/, /disorders/, etc.
    Mirrors original WP category URL prefix."""

    subpage_types = ["blog.BlogPage"]
    parent_page_types = ["home.HomePage"]

    def get_context(self, request):
        context = super().get_context(request)
        posts = BlogPage.objects.child_of(self).live().order_by("-date")
        paginator = Paginator(posts, 12)
        page_num = request.GET.get("page", 1)
        context["posts"] = paginator.get_page(page_num)
        return context

    class Meta:
        verbose_name = "section page"


class BlogPage(Page):
    date = models.DateField("Post date")
    excerpt = models.TextField(blank=True)
    meta_description = models.CharField(max_length=320, blank=True)
    featured_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    body = StreamField(
        [
            ("rich_text", RichTextBlock()),
            ("html", RawHTMLBlock()),
            ("image", ImageChooserBlock()),
        ],
        use_json_field=True,
    )
    categories = ParentalManyToManyField(BlogCategory, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("date"),
        FieldPanel("excerpt"),
        FieldPanel("meta_description"),
        FieldPanel("featured_image"),
        FieldPanel("categories", widget=forms.CheckboxSelectMultiple),
        FieldPanel("body"),
    ]

    parent_page_types = ["blog.BlogIndexPage", "blog.SectionPage"]

    def get_context(self, request):
        context = super().get_context(request)
        context["related_posts"] = (
            BlogPage.objects.live()
            .exclude(pk=self.pk)
            .order_by("-date")[:3]
        )
        return context

    class Meta:
        verbose_name = "blog post"
