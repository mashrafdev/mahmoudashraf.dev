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
