from django.test import TestCase, override_settings


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class AuthFormControlTests(TestCase):
    """Auth widgets share the control primitive and keep the reveal button clear."""

    def test_password_input_reserves_space_for_the_reveal_button(self):
        response = self.client.get("/accounts/login/")
        self.assertEqual(response.status_code, 200)

        html = response.content.decode()
        self.assertIn("form-control pr-12", html)
        self.assertNotIn("pl-3 pr-12", html)
        self.assertNotIn("px-3 py-2 text-primary shadow-md border border-neutral-700", html)

    def test_auth_widgets_use_the_shared_control_primitive(self):
        response = self.client.get("/accounts/login/")
        html = response.content.decode()

        self.assertIn('class="peer form-control', html)
        self.assertIn('class="form-control pr-12', html)
        self.assertIn('class="form-check ', html)
        self.assertIn("form-action", html)
        self.assertNotIn("focus:ring-accent/50", html)

    def test_auth_screens_use_the_contact_panel_and_display_heading(self):
        for url in (
            "/accounts/login/",
            "/accounts/signup/",
            "/accounts/password/reset/",
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()

                self.assertIn('class="surface-panel ', html)
                self.assertIn("font-heading font-bold", html)
                self.assertNotIn("bg-card", html)

    def test_social_provider_buttons_are_square_secondary_actions(self):
        html = self.client.get("/accounts/login/").content.decode()

        self.assertIn('class="social-provider"', html)
        self.assertIn('aria-hidden="true"', html)
        self.assertNotIn("bg-primary text-black px-5 py-2.5 rounded-md", html)
