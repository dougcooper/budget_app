# Generated manually

from plain import postgres
from plain.postgres import migrations


def migrate_store_text_to_fk(apps, schema_editor):
    """Create Store records from existing purchase.store text values."""
    # Insert distinct non-empty store names
    schema_editor.execute(
        """
        INSERT INTO budget_store (name, created_at)
        SELECT DISTINCT TRIM(store), NOW()
        FROM budget_purchase
        WHERE store IS NOT NULL AND TRIM(store) != ''
        ON CONFLICT DO NOTHING
        """
    )
    # Link purchases to stores
    schema_editor.execute(
        """
        UPDATE budget_purchase
        SET store_id_id = s.id
        FROM budget_store s
        WHERE TRIM(budget_purchase.store) = s.name
        """
    )


class Migration(migrations.Migration):
    dependencies = [
        ("budget", "0010_recurringexpenseamounthistory"),
    ]

    operations = [
        migrations.CreateModel(
            name="Store",
            fields=[
                ("id", postgres.PrimaryKeyField()),
                ("name", postgres.TextField()),
                ("created_at", postgres.DateTimeField(create_now=True)),
            ],
            options={
                "ordering": ["name"],
            },
        ),
        migrations.AddField(
            model_name="purchase",
            name="store_id",
            field=postgres.ForeignKeyField(
                to="budget.store",
                on_delete=postgres.SET_NULL,
                allow_null=True,
                required=False,
            ),
        ),
        migrations.RunPython(migrate_store_text_to_fk),
        migrations.RemoveField(
            model_name="purchase",
            name="store",
        ),
        migrations.RenameField(
            model_name="purchase",
            old_name="store_id",
            new_name="store",
        ),
    ]
