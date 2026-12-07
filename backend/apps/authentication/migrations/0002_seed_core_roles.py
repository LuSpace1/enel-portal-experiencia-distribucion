"""Migración de datos para crear de forma idempotente los roles técnicos base de Portal Experiencia."""

from django.db import migrations


CORE_ROLES = (
    ("DX_Admin", "Administrador Técnico (SCIM): identidades, roles y administración Django."),
    ("DX_CMS_Admin", "Administrador Editorial (CMS): edición, publicación, medios y analíticas."),
)


def seed_core_roles(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Role = apps.get_model("authentication", "Role")
    db_alias = schema_editor.connection.alias

    for display_name, description in CORE_ROLES:
        group, _ = Group.objects.using(db_alias).get_or_create(name=display_name)
        role = Role.objects.using(db_alias).filter(display_name=display_name).first()
        if role is None:
            Role.objects.using(db_alias).create(
                display_name=display_name,
                kind="TECHNICAL",
                technical_group=group,
                description=description,
                is_active=True,
            )
        elif role.technical_group_id is None:
            role.technical_group = group
            role.save(using=db_alias, update_fields=["technical_group"])


def unseed_core_roles(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Role = apps.get_model("authentication", "Role")
    db_alias = schema_editor.connection.alias
    names = [name for name, _ in CORE_ROLES]
    Role.objects.using(db_alias).filter(display_name__in=names).delete()
    Group.objects.using(db_alias).filter(name__in=names).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("authentication", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_core_roles, reverse_code=unseed_core_roles),
    ]
