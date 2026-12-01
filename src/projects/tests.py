from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from wagtail.models import Page, Site

from src.home.models import HomePage
from src.projects.models import ProjectPage, ProjectsIndexPage


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class ProjectCardSurfaceTests(TestCase):
    """Project cards compose the shared standard surface and hover vocabulary."""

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

        cls.index = ProjectsIndexPage(title="Projects", slug="projects")
        cls.home.add_child(instance=cls.index)
        cls.index.save_revision().publish()

        cls.project = ProjectPage(
            title="A test project",
            slug="a-test-project",
            short_description="A project used to verify the shared card surface.",
        )
        cls.index.add_child(instance=cls.project)
        cls.project.save_revision().publish()

    def test_project_index_uses_the_standard_surface(self):
        html = self.client.get("/projects/").content.decode()

        self.assertIn("surface-card surface-interactive", html)
        self.assertNotIn("bg-darker shadow-lg", html)
        self.assertNotIn("hover:-translate-y-1.5", html)
        self.assertNotIn("border-b-[3px] border-gradient-1", html)

    def test_featured_block_uses_the_media_feature_surface(self):
        html = render_to_string("blocks/featured_projects_block.html", {"projects": [self.project]})

        self.assertIn("surface-card surface-feature surface-feature--media", html)
        self.assertNotIn("bg-darker rounded-t", html)
        self.assertNotIn("absolute bottom-0 left-0 w-full ht-0.5", html)
