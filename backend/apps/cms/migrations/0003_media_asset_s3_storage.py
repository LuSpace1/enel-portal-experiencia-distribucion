from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("cms", "0002_published_version_history"),
    ]

    operations = [
        migrations.AlterField(
            model_name="mediaasset",
            name="file",
            field=models.BinaryField(
                blank=True,
                editable=False,
                help_text="Solo se usa cuando el almacenamiento es la base de datos.",
                null=True,
                verbose_name="Archivo local",
            ),
        ),
        migrations.AddField(
            model_name="mediaasset",
            name="storage_backend",
            field=models.CharField(
                default="database",
                editable=False,
                max_length=20,
                verbose_name="Almacenamiento",
            ),
        ),
        migrations.AddField(
            model_name="mediaasset",
            name="storage_key",
            field=models.CharField(
                blank=True,
                default="",
                editable=False,
                max_length=1024,
                verbose_name="Clave de almacenamiento",
            ),
        ),
    ]
