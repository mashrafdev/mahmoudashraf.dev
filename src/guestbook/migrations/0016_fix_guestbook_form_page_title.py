from django.db import migrations

OLD_TITLE = "new"
CORRECT_TITLE = "Sign the Guestbook"


def fix_guestbook_form_page_title(apps, schema_editor):
    GuestbookFormPage = apps.get_model("guestbook", "GuestbookFormPage")
    Revision = apps.get_model("wagtailcore", "Revision")

    for page in GuestbookFormPage.objects.filter(title=OLD_TITLE):
        page.title = CORRECT_TITLE
        page.draft_title = CORRECT_TITLE
        page.save(update_fields=["title", "draft_title"])

        # Keep Wagtail's revision history consistent with the live page so the
        # admin editor does not reopen with the old "new" title.
        for revision in Revision.objects.filter(
            content_type_id=page.content_type_id,
            object_id=str(page.pk),
        ):
            content = revision.content or {}
            if content.get("title") != OLD_TITLE:
                continue
            content["title"] = CORRECT_TITLE
            revision.content = content
            revision.save(update_fields=["content"])


class Migration(migrations.Migration):
    dependencies = [
        ("guestbook", "0015_alter_guestbook_message"),
    ]

    operations = [
        migrations.RunPython(fix_guestbook_form_page_title, migrations.RunPython.noop),
    ]
