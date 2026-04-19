# Generated manually — remove allow_null after backfill

from plain import postgres
from plain.postgres import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("budget", "0004_backfill_category"),
    ]

    operations = [
        migrations.AlterField(
            model_name="purchase",
            name="category_id",
            field=postgres.ForeignKeyField(
                on_delete=postgres.CASCADE, to="budget.category"
            ),
        ),
        migrations.AlterField(
            model_name="recurringexpense",
            name="category_id",
            field=postgres.ForeignKeyField(
                on_delete=postgres.CASCADE, to="budget.category"
            ),
        ),
    ]
