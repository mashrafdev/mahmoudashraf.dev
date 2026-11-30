from django.db import migrations

OLD_SITE_NAME = "Mahmod Ashraf"
CORRECT_SITE_NAME = "Mahmoud Ashraf"


def fix_site_name(apps, schema_editor):
    Site = apps.get_model("wagtailcore", "Site")
    Site.objects.filter(site_name=OLD_SITE_NAME).update(site_name=CORRECT_SITE_NAME)


class Migration(migrations.Migration):
    dependencies = [
        ("base", "0013_alter_genericpage_body"),
    ]

    operations = [
        migrations.RunPython(fix_site_name, migrations.RunPython.noop),
    ]
