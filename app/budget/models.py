from __future__ import annotations

import datetime
from decimal import Decimal

from plain import postgres
from plain.postgres import types


class FrequencyChoices(postgres.TextChoices):
    WEEKLY = "weekly", "Weekly"
    BIWEEKLY = "biweekly", "Bi-Weekly"
    MONTHLY = "monthly", "Monthly"
    QUARTERLY = "quarterly", "Quarterly"
    ANNUAL = "annual", "Annual"


@postgres.register_model
class Category(postgres.Model):
    name: str = types.TextField()
    created_at: datetime.datetime = types.DateTimeField(create_now=True)

    model_options = postgres.Options(
        ordering=["name"],
        constraints=[
            postgres.UniqueConstraint(
                fields=["name"], name="budget_category_name_unique"
            )
        ],
    )

    def __str__(self) -> str:
        return self.name


@postgres.register_model
class Store(postgres.Model):
    name: str = types.TextField()
    created_at: datetime.datetime = types.DateTimeField(create_now=True)

    model_options = postgres.Options(
        ordering=["name"],
        constraints=[
            postgres.UniqueConstraint(fields=["name"], name="budget_store_name_unique")
        ],
    )

    def __str__(self) -> str:
        return self.name


@postgres.register_model
class Purchase(postgres.Model):
    description: str = types.TextField()
    amount: Decimal = types.DecimalField(max_digits=10, decimal_places=2)
    date: datetime.date = types.DateField()
    category: Category = types.ForeignKeyField(
        "budget.Category", on_delete=postgres.CASCADE
    )
    store: Store | None = types.ForeignKeyField(
        "budget.Store", on_delete=postgres.SET_NULL, allow_null=True, required=False
    )
    created_at: datetime.datetime = types.DateTimeField(create_now=True)
    tags: types.ManyToManyManager = types.ManyToManyField(
        "budget.Tag", through="budget.PurchaseTag"
    )

    model_options = postgres.Options(
        ordering=["-date", "-created_at"],
    )

    def __str__(self) -> str:
        return f"{self.description} (${self.amount})"


@postgres.register_model
class RecurringExpense(postgres.Model):
    name: str = types.TextField()
    amount: Decimal = types.DecimalField(max_digits=10, decimal_places=2)
    frequency: str = types.TextField(
        choices=FrequencyChoices.choices,
        default=FrequencyChoices.MONTHLY,
    )
    category: Category = types.ForeignKeyField(
        "budget.Category", on_delete=postgres.CASCADE
    )
    due_day: int | None = types.IntegerField(allow_null=True, required=False)
    due_month: int | None = types.IntegerField(allow_null=True, required=False)
    created_at: datetime.datetime = types.DateTimeField(create_now=True)
    tags: types.ManyToManyManager = types.ManyToManyField(
        "budget.Tag", through="budget.RecurringExpenseTag"
    )

    model_options = postgres.Options(
        ordering=["name"],
    )

    def __str__(self) -> str:
        return f"{self.name} (${self.amount}/{self.frequency})"

    @property
    def monthly_amount(self) -> Decimal:
        if self.frequency == FrequencyChoices.WEEKLY:
            return self.amount * Decimal("52") / Decimal("12")
        elif self.frequency == FrequencyChoices.BIWEEKLY:
            return self.amount * Decimal("26") / Decimal("12")
        elif self.frequency == FrequencyChoices.QUARTERLY:
            return self.amount / Decimal("3")
        elif self.frequency == FrequencyChoices.ANNUAL:
            return self.amount / Decimal("12")
        return self.amount  # monthly


@postgres.register_model
class RecurringExpenseAmountHistory(postgres.Model):
    expense: RecurringExpense = types.ForeignKeyField(
        "budget.RecurringExpense", on_delete=postgres.CASCADE
    )
    amount: Decimal = types.DecimalField(max_digits=10, decimal_places=2)
    effective_from: datetime.date = types.DateField()
    note: str = types.TextField(default="", required=False)

    model_options = postgres.Options(
        ordering=["-effective_from"],
    )

    def __str__(self) -> str:
        return f"{self.expense.name} ${self.amount} from {self.effective_from}"


@postgres.register_model
class Tag(postgres.Model):
    name: str = types.TextField()
    created_at: datetime.datetime = types.DateTimeField(create_now=True)

    model_options = postgres.Options(
        ordering=["name"],
        constraints=[
            postgres.UniqueConstraint(fields=["name"], name="budget_tag_name_unique")
        ],
    )

    def __str__(self) -> str:
        return self.name


@postgres.register_model
class PurchaseTag(postgres.Model):
    purchase: Purchase = types.ForeignKeyField(
        "budget.Purchase", on_delete=postgres.CASCADE
    )
    tag: Tag = types.ForeignKeyField("budget.Tag", on_delete=postgres.CASCADE)

    model_options = postgres.Options(
        constraints=[
            postgres.UniqueConstraint(
                fields=["purchase", "tag"], name="budget_purchasetag_unique"
            )
        ],
    )


@postgres.register_model
class RecurringExpenseTag(postgres.Model):
    expense: RecurringExpense = types.ForeignKeyField(
        "budget.RecurringExpense", on_delete=postgres.CASCADE
    )
    tag: Tag = types.ForeignKeyField("budget.Tag", on_delete=postgres.CASCADE)

    model_options = postgres.Options(
        constraints=[
            postgres.UniqueConstraint(
                fields=["expense", "tag"], name="budget_recurringexpensetag_unique"
            )
        ],
    )


@postgres.register_model
class RecurringIncome(postgres.Model):
    name: str = types.TextField()
    amount: Decimal = types.DecimalField(max_digits=10, decimal_places=2)
    frequency: str = types.TextField(
        choices=FrequencyChoices.choices,
        default=FrequencyChoices.MONTHLY,
    )
    created_at: datetime.datetime = types.DateTimeField(create_now=True)

    model_options = postgres.Options(
        ordering=["name"],
    )

    def __str__(self) -> str:
        return f"{self.name} (${self.amount}/{self.frequency})"

    @property
    def monthly_amount(self) -> Decimal:
        if self.frequency == FrequencyChoices.WEEKLY:
            return self.amount * Decimal("52") / Decimal("12")
        elif self.frequency == FrequencyChoices.BIWEEKLY:
            return self.amount * Decimal("26") / Decimal("12")
        elif self.frequency == FrequencyChoices.QUARTERLY:
            return self.amount / Decimal("3")
        elif self.frequency == FrequencyChoices.ANNUAL:
            return self.amount / Decimal("12")
        return self.amount  # monthly
