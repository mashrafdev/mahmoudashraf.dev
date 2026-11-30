from django.test import SimpleTestCase
from wagtail.rich_text import RichText

from src.base.blocks.text import HeadingBlock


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
