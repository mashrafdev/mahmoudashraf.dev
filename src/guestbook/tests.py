import re
from importlib import import_module

from django.apps import apps
from django.template.loader import render_to_string
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from wagtail.models import Page, Site

from src.guestbook.data import get_guestbook_editor_presets
from src.guestbook.forms import GuestbookForm
from src.guestbook.models import Guestbook, GuestbookFormPage, GuestbookIndexPage
from src.home.models import HomePage

site_name_fix = import_module("src.base.migrations.0014_fix_site_name_typo")
guestbook_title_fix = import_module("src.guestbook.migrations.0016_fix_guestbook_form_page_title")


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class PageTitleSmokeTests(TestCase):
    """Regression coverage for the wrong site name and "new" guestbook title."""

    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()

        cls.home = HomePage(title="Home", slug="test-home", introduction="")
        root.add_child(instance=cls.home)
        cls.home.save_revision().publish()

        cls.site = Site.objects.get(is_default_site=True)
        cls.site.hostname = "testserver"
        cls.site.site_name = "Mahmod Ashraf"
        cls.site.root_page = cls.home
        cls.site.save()

        cls.guestbook = GuestbookIndexPage(title="Guestbook", slug="guestbook")
        cls.home.add_child(instance=cls.guestbook)
        cls.guestbook.save_revision().publish()

        cls.guestbook_form = GuestbookFormPage(title="new", slug="new")
        cls.guestbook.add_child(instance=cls.guestbook_form)
        cls.guestbook_form.save_revision().publish()

    def test_data_fixes_render_correct_titles(self):
        site_name_fix.fix_site_name(apps, None)
        guestbook_title_fix.fix_guestbook_form_page_title(apps, None)

        home_response = self.client.get("/")
        self.assertContains(home_response, "<title>Home — Mahmoud Ashraf</title>")
        self.assertNotContains(home_response, "Mahmod Ashraf")

        guestbook_response = self.client.get("/guestbook/new/")
        self.assertContains(
            guestbook_response,
            "<title>Sign the Guestbook — Mahmoud Ashraf</title>",
        )
        self.assertNotContains(guestbook_response, "<title>new")


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class GuestbookFormControlTests(TestCase):
    def test_form_widgets_use_the_shared_control_primitive(self):
        html = str(GuestbookForm())

        self.assertIn("form-control", html)
        self.assertIn("form-select", html)
        self.assertIn("form-option", html)
        self.assertIn("form-check", html)
        self.assertNotIn("focus:ring-accent/50", html)


class GuestbookSubmitPlacementTests(TestCase):
    def render_form_block(self):
        request = RequestFactory().get("/guestbook/new/")
        return render_to_string(
            "blocks/guestbook_form_block.html",
            {
                "form": GuestbookForm(),
                "guestbook_editor_presets": get_guestbook_editor_presets(),
            },
            request=request,
        )

    def test_desktop_submit_is_inside_the_form_and_mobile_submit_is_associated(self):
        html = self.render_form_block()
        form_match = re.search(r'<form\b[^>]*id="guestbook-form".*?</form>', html, re.DOTALL)
        self.assertIsNotNone(form_match)
        assert form_match is not None
        form_html = form_match.group(0)

        self.assertIn('id="guestbook-submit-button-desktop"', form_html)
        self.assertNotIn('id="guestbook-submit-button"', form_html)
        self.assertIn('form="guestbook-form"', html)
        self.assertIn('id="guestbook-submit-button"', html)
        self.assertNotIn('id="spinner"', html)

    def test_invalid_htmx_submission_keeps_the_desktop_submit(self):
        response = self.client.post(
            reverse("guestbook"),
            {"name": "", "emoji": "", "message": "", "style": "", "url": "", "radius": ""},
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="guestbook-submit-button-desktop"')
        self.assertNotContains(response, 'id="guestbook-submit-button"')


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class GuestbookCardSurfaceTests(TestCase):
    """Guestbook cards use the standard surface without a hover scale."""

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

        cls.guestbook = GuestbookIndexPage(title="Guestbook", slug="guestbook")
        cls.home.add_child(instance=cls.guestbook)
        cls.guestbook.save_revision().publish()

        Guestbook.objects.create(
            name="Visitor",
            emoji="✨",
            message="Hello!",
            message_html="<p>Hello!</p>",
            style=Guestbook.StylePreset.RETRO,
            radius=Guestbook.BorderRadius.SLIGHT,
        )

    def test_guestbook_cards_use_the_standard_surface(self):
        html = self.client.get("/guestbook/").content.decode()

        self.assertIn("surface-card", html)
        self.assertIn("bg-darker text-accent font-mono rounded", html)
        self.assertNotIn("hover:scale-[1.01]", html)
        self.assertNotIn("shadow-xl border border-neutral-700 bg-neutral-900", html)

    def test_guestbook_cards_use_the_shared_card_metadata(self):
        html = self.client.get("/guestbook/").content.decode()

        self.assertIn("card-title card-title--standard", html)
        self.assertIn('class="card-meta font-medium"', html)
        self.assertIn('class="block card-meta"', html)
        self.assertRegex(html, r'<time class="block card-meta"[\s\S]*?</time>')
