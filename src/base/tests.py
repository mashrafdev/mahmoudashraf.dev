from pathlib import Path

from django.template import Context, Template
from django.test import SimpleTestCase, TestCase, override_settings
from wagtail.models import Page, Site
from wagtail.rich_text import RichText

from src.base.blocks.text import HeadingBlock
from src.base.models import Webring
from src.home.models import HomePage


class TouchTargetPrimitiveTests(SimpleTestCase):
    """Interactive primitives keep the 44px comfort target without growing icons."""

    def render(self, markup):
        return Template(markup).render(Context({}))

    def test_buttons_keep_a_44px_minimum_height(self):
        html = self.render("{% load button_tags %}{% button %}Submit{% endbutton %}")

        self.assertIn("min-h-11", html)

    def test_icon_only_links_keep_a_44px_square_target(self):
        html = self.render(
            '{% load link_tags %}{% link href="/" icon="github" %}{% endlink %}'
        )

        self.assertIn("min-h-11 min-w-11", html)

    def test_header_nav_variants_keep_a_44px_minimum_height(self):
        for variant in ("nav", "nav_active", "auth"):
            html = self.render(
                '{% load link_tags %}'
                f'{{% link href="/" variant="{variant}" %}}Link{{% endlink %}}'
            )

            self.assertIn("min-h-11", html, variant)

    def test_footer_text_navigation_expands_on_coarse_pointers(self):
        css = (Path(__file__).resolve().parents[2] / "src/resources/css/app.css").read_text()

        self.assertIn(".footer-nav-link {", css)
        self.assertIn("@media (pointer: coarse)", css)
        self.assertIn("min-block-size: var(--target-size);", css)


class HeadingBlockAnchorTests(SimpleTestCase):
    """The heading anchor must be one link named by its visible text."""

    def render_heading(self, *, use_anchor=True):
        return HeadingBlock().render(
            {
                "heading_text": RichText("<p>Alacritty</p>"),
                "size": "h2",
                "text_position": "left",
                "use_anchor": use_anchor,
            }
        )

    def test_anchor_renders_a_single_link(self):
        html = self.render_heading()

        self.assertEqual(html.count("<a "), 1)
        self.assertIn('href="#alacritty"', html)
        self.assertIn("Alacritty", html)
        self.assertIn('<span class="sr-only"> permalink</span>', html)
        self.assertIn('aria-hidden="true"', html)
        self.assertNotIn("aria-label=", html)

    def test_heading_without_anchor_has_no_link(self):
        html = self.render_heading(use_anchor=False)

        self.assertNotIn("<a ", html)
        self.assertIn("Alacritty", html)


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class NonWagtailMetadataTests(TestCase):
    """Search and 404 render full document metadata without a Wagtail SEO page."""

    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()

        cls.home = HomePage(title="Home", slug="test-home", introduction="")
        root.add_child(instance=cls.home)
        cls.home.save_revision().publish()

        site = Site.objects.get(is_default_site=True)
        site.hostname = "testserver"
        site.site_name = "Mahmoud Ashraf"
        site.root_page = cls.home
        site.save()

    def test_search_results_have_title_and_metadata(self):
        response = self.client.get("/search/", {"q": "rust"})
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()

        self.assertEqual(html.count("<title>"), 1)
        self.assertRegex(html, r"<title>\s*Search: rust — Mahmoud Ashraf\s*</title>")
        self.assertIn('content="noindex, follow"', html)
        self.assertIn('rel="canonical"', html)
        self.assertIn('name="description"', html)
        self.assertIn('property="og:title" content="Search: rust — Mahmoud Ashraf"', html)
        self.assertIn('name="twitter:title" content="Search: rust — Mahmoud Ashraf"', html)

    def test_search_without_query_has_title_and_metadata(self):
        response = self.client.get("/search/")
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()

        self.assertEqual(html.count("<title>"), 1)
        self.assertRegex(html, r"<title>\s*Search — Mahmoud Ashraf\s*</title>")
        self.assertIn('content="noindex, follow"', html)
        self.assertIn('name="description"', html)

    def test_search_title_uses_configured_site_name(self):
        site = Site.objects.get(is_default_site=True)
        site.site_name = "Example Site"
        site.save()

        response = self.client.get("/search/")
        self.assertIn("Search — Example Site", response.content.decode())

    def test_404_has_title_and_metadata_without_canonical(self):
        response = self.client.get("/test404/")
        self.assertEqual(response.status_code, 404)
        html = response.content.decode()

        self.assertEqual(html.count("<title>"), 1)
        self.assertRegex(html, r"<title>\s*404 – Page not found — Mahmoud Ashraf\s*</title>")
        self.assertIn('content="noindex, follow"', html)
        self.assertNotIn('rel="canonical"', html)
        self.assertIn('name="description"', html)
        self.assertIn('property="og:title"', html)

    def test_wagtail_page_title_is_not_duplicated(self):
        response = self.client.get("/")
        html = response.content.decode()

        self.assertEqual(html.count("<title>"), 1)
        self.assertIn("<title>Home — Mahmoud Ashraf</title>", html)


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class SharedSurfaceTests(TestCase):
    """Contact and auth share one gradient panel instead of raw card recipes."""

    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()
        home = HomePage(
            title="Home",
            slug="test-home",
            introduction="",
            body=[("contact_form", {"type": "form"})],
        )
        root.add_child(instance=home)
        home.save_revision().publish()

        site = Site.objects.get(is_default_site=True)
        site.hostname = "testserver"
        site.root_page = home
        site.site_name = "Mahmoud Ashraf"
        site.save()

    def test_contact_form_uses_the_shared_panel_primitive(self):
        html = self.client.get("/").content.decode()

        self.assertIn('class="surface-panel w-full flex flex-col gap-6"', html)
        self.assertNotIn("bg-gradient-to-br from-darker/90 to-dark/50", html)


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class GradientRuleTests(TestCase):
    """The brand gradient is a static 2px edge, never an action or hover state."""

    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()
        home = HomePage(
            title="Home",
            slug="test-home",
            introduction="",
            body=[("contact_form", {"type": "form"})],
        )
        root.add_child(instance=home)
        home.save_revision().publish()

        site = Site.objects.get(is_default_site=True)
        site.hostname = "testserver"
        site.root_page = home
        site.site_name = "Mahmoud Ashraf"
        site.save()

    def test_header_and_footer_share_one_two_pixel_boundary(self):
        html = self.client.get("/").content.decode()

        self.assertIn("site-header__surface gradient-boundary pb-0.5 shadow", html)
        self.assertIn("w-full h-0.5 gradient-boundary", html)
        self.assertNotIn("from-gradient-1", html)
        self.assertNotIn("to-gradient-2", html)
        self.assertNotIn("bg-gradient-1", html)

    def test_primary_action_uses_a_solid_brand_color(self):
        html = self.client.get("/").content.decode()

        self.assertIn("bg-brand-teal", html)
        self.assertIn("surface-panel", html)

    def test_gradient_contract_is_centralized(self):
        css = (Path(__file__).resolve().parents[2] / "src/resources/css/app.css").read_text()

        self.assertIn("--gradient-brand:", css)
        self.assertIn("--gradient-brand-block:", css)
        self.assertIn("--gradient-edge-size: 2px;", css)
        self.assertNotIn("--color-gradient-1", css)
        self.assertNotIn("--color-gradient-2", css)


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class FooterWebringBandTests(TestCase):
    """The footer webring band uses the shared footer heading and surface."""

    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()
        home = HomePage(title="Home", slug="test-home", introduction="")
        root.add_child(instance=home)
        home.save_revision().publish()

        site = Site.objects.get(is_default_site=True)
        site.hostname = "testserver"
        site.root_page = home
        site.site_name = "Mahmoud Ashraf"
        site.save()

        Webring.objects.create(
            title="Test Ring",
            icon="🔗",
            link="https://example.com/",
            previous_link="https://example.com/previous",
            next_link="https://example.com/next",
        )

    def test_footer_webring_band_uses_shared_footer_heading_and_surface(self):
        html = self.client.get("/").content.decode()

        self.assertIn('id="webrings-heading"', html)
        self.assertIn("Webrings", html)
        self.assertIn("Explore the independent web", html)
        self.assertIn('class="footer-heading"', html)
        self.assertIn('class="surface-webring"', html)
        self.assertIn('aria-label="Previous site in Test Ring"', html)
        self.assertIn('aria-label="Next site in Test Ring"', html)
        self.assertIn("min-h-11 min-w-11", html)
