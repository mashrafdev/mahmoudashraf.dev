from datetime import date

from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from wagtail.models import Page, Site

from src.base.models import Technology
from src.home.models import HomePage
from src.projects.models import (
    ProjectPage,
    ProjectPageTechnologyRelationship,
    ProjectsIndexPage,
)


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

        technology = Technology.objects.create(name="Django")
        _ = ProjectPageTechnologyRelationship.objects.create(
            page=cls.project,
            technology=technology,
        )

    def test_project_index_uses_the_standard_surface(self):
        html = self.client.get("/projects/").content.decode()

        self.assertIn("surface-card surface-interactive", html)
        self.assertNotIn("bg-darker shadow-lg", html)
        self.assertNotIn("hover:-translate-y-1.5", html)
        self.assertNotIn("border-b-[3px] border-gradient-1", html)

    def test_project_index_uses_the_shared_card_anatomy(self):
        html = self.client.get("/projects/").content.decode()

        self.assertIn("project-card project-card--compact", html)
        self.assertIn("project-card__title", html)
        self.assertIn("project-card__summary", html)
        self.assertIn("project-card__tag", html)
        self.assertIn("Django", html)
        self.assertIn("project-card__cta", html)
        self.assertIn("View Project", html)
        self.assertIn("card-title card-title--feature", html)
        self.assertIn("card-copy", html)
        self.assertIn("project-card__tag card-chip", html)

    def test_featured_block_uses_the_media_feature_surface(self):
        html = render_to_string("blocks/featured_projects_block.html", {"projects": [self.project]})

        self.assertIn("surface-card surface-feature surface-feature--media", html)
        self.assertNotIn("bg-darker rounded-t", html)
        self.assertNotIn("absolute bottom-0 left-0 w-full ht-0.5", html)

    def test_project_card_variants_share_title_and_action_markup(self):
        compact = render_to_string(
            "projects/project_card.html",
            {"project": self.project, "variant": "compact"},
        )
        featured = render_to_string(
            "projects/project_card.html",
            {"project": self.project, "variant": "featured"},
        )

        shared_title = (
            'class="project-card__title card-title card-title--feature '
            'group-hover:text-accent leading-snug line-clamp-2"'
        )
        self.assertIn(shared_title, compact)
        self.assertIn(shared_title, featured)
        self.assertIn("project-card__cta", compact)
        self.assertIn("project-card__cta", featured)
        self.assertNotIn("opacity-0", compact)
        self.assertNotIn("opacity-0", featured)
        self.assertIn("p-6", featured)
        self.assertIn("surface-card surface-interactive", compact)
        self.assertIn("surface-card surface-feature surface-feature--media", featured)

    def test_project_card_omits_a_blank_date_row(self):
        html = render_to_string(
            "projects/project_card.html",
            {"project": self.project, "variant": "compact"},
        )

        self.assertNotIn("project-card__date", html)
        self.assertNotIn("calendar-blank", html)

    def test_project_card_marks_an_open_ended_date_as_present(self):
        project = ProjectPage(
            title="Open ended project",
            slug="open-ended-project",
            start_date=date(2024, 1, 1),
        )
        self.index.add_child(instance=project)

        html = render_to_string(
            "projects/project_card.html",
            {"project": project, "variant": "compact"},
        )

        self.assertIn("2024", html)
        self.assertIn("Present", html)
        self.assertIn("project-card__date", html)
