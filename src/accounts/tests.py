from django.test import TestCase, override_settings


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class PasswordFieldLayoutTests(TestCase):
    """The reveal button must not sit on top of long password values."""

    def test_password_input_reserves_space_for_the_reveal_button(self):
        response = self.client.get("/accounts/login/")
        self.assertEqual(response.status_code, 200)

        html = response.content.decode()
        self.assertIn("pl-3 pr-12", html)
        self.assertNotIn("px-3 py-2 text-primary shadow-md border border-neutral-700", html)
