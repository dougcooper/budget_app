from plain.postgres import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("budget", "0007_tag_purchasetag_purchase_tags_recurringexpensetag_and_more"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                ALTER TABLE budget_tag ADD CONSTRAINT budget_tag_name_unique UNIQUE (name);
                ALTER TABLE budget_purchasetag ADD CONSTRAINT budget_purchasetag_unique UNIQUE (purchase_id, tag_id);
                ALTER TABLE budget_purchasetag ADD CONSTRAINT budget_purchasetag_tag_id_dddace1a_fk_budget_tag_id
                    FOREIGN KEY (tag_id) REFERENCES budget_tag(id) ON DELETE CASCADE DEFERRABLE INITIALLY DEFERRED;
                ALTER TABLE budget_purchasetag ADD CONSTRAINT budget_purchasetag_purchase_id_fk
                    FOREIGN KEY (purchase_id) REFERENCES budget_purchase(id) ON DELETE CASCADE DEFERRABLE INITIALLY DEFERRED;
                ALTER TABLE budget_recurringexpensetag ADD CONSTRAINT budget_recurringexpensetag_unique UNIQUE (expense_id, tag_id);
                ALTER TABLE budget_recurringexpensetag ADD CONSTRAINT budget_recurringexpe_expense_id_482a12fa_fk_budget_re
                    FOREIGN KEY (expense_id) REFERENCES budget_recurringexpense(id) ON DELETE CASCADE DEFERRABLE INITIALLY DEFERRED;
                ALTER TABLE budget_recurringexpensetag ADD CONSTRAINT budget_recurringexpensetag_tag_id_a357129b_fk_budget_tag_id
                    FOREIGN KEY (tag_id) REFERENCES budget_tag(id) ON DELETE CASCADE DEFERRABLE INITIALLY DEFERRED;
            """,
        ),
    ]
