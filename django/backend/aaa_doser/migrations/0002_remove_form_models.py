from django.db import migrations


class Migration(migrations.Migration):
    """Django no longer manages these form-only models.

    Nothing is deleted: the (always empty) tables stay in the database.
    """

    dependencies = [("aaa_doser", "0001_initial")]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.DeleteModel(name="predictAAAData"),
            ]
        ),
    ]
