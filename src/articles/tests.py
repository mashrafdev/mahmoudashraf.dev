from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from wagtail.models import Page, Site

from src.articles.models import ArticlePage, ArticlesPageIndex
from src.home.models import HomePage


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class BlogArchiveSurfaceTests(TestCase):
    """The blog archive uses the named compact-list surface, not a raw divided list."""

    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()

        cls.home = HomePage(title="Home", slug="test-home", introduction="")
        root.add_child(instance=cls.home)
        cls.home.save_revision().publish()

        site = Site.objects.get(is_default_site=True)
        site.hostname = "testserver"
        site.root_page = cls.home
        site.site_name = "Mahmoud Ashraf"
        site.save()

        cls.index = ArticlesPageIndex(title="Blog", slug="blog", introduction="")
        cls.home.add_child(instance=cls.index)
        cls.index.save_revision().publish()

        cls.post = ArticlePage(
            title="A test post",
            slug="a-test-post",
            body=[
                (
                    "article",
                    {
                        "summary": "A test summary",
                        "body": [("rich_text", "<p>Test body</p>")],
                    },
                )
            ],
        )
        cls.index.add_child(instance=cls.post)
        cls.post.save_revision().publish()

    def test_archive_uses_the_compact_list_primitive(self):
        html = self.client.get("/blog/").content.decode()

        self.assertIn('class="h-feed surface-list', html)
        self.assertIn('class="h-entry surface-list-row"', html)
        self.assertIn('class="surface-list-title"', html)
        self.assertIn('class="u-url p-name surface-list-link"', html)
        self.assertIn('class="dt-published surface-list-meta"', html)
        self.assertNotIn("divide-y divide-neutral-700", html)

    def test_featured_card_uses_the_shared_surface_recipe(self):
        html = render_to_string("posts/blocks/article_compact.html", {"post": self.post})

        self.assertIn("surface-card surface-feature", html)
        self.assertNotIn("bg-darker shadow-lg", html)
        self.assertNotIn("hover:-translate-y-[2px]", html)
        self.assertNotIn("hover:bg-neutral-800/50", html)

    def test_featured_card_uses_the_shared_type_scale_and_metadata(self):
        html = render_to_string("posts/blocks/article_compact.html", {"post": self.post})

        self.assertIn("card-title card-title--feature", html)
        self.assertIn("card-meta", html)
