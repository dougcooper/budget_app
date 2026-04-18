from __future__ import annotations

import datetime
from decimal import Decimal

from plain import postgres
from plain.postgres import types


class FrequencyChoices(postgres.TextChoices):
    WEEKLY = "weekly", "Weekly"
    MONTHLY = "monthly", "Monthly"
    YEARLY = "yearly", "Yearly"


@postgres.register_model
class Purchase(postgres.Model):
    description: str = types.TextField()
    amount: Decimal = types.DecimalField(max_digits=10, decimal_places=2)
    date: datetime.date = types.DateField()
    category: str = types.TextField(default="", required=False)
    created_at: datetime.datetime = types.DateTimeField(create_now=True)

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
    created_at: datetime.datetime = types.DateTimeField(create_now=True)

    model_options = postgres.Options(
        ordering=["name"],
    )

    def __str__(self) -> str:
        return f"{self.name} (${self.amount}/{self.frequency})"

    @property
    def monthly_amount(self) -> Decimal:
        if self.frequency == FrequencyChoices.WEEKLY:
            return self.amount * Decimal("4.333")
        elif self.frequency == FrequencyChoices.YEARLY:
            return self.amount / Decimal("12")
        return self.amount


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
            return self.amount * Decimal("4.333")
        elif self.frequency == FrequencyChoices.YEARLY:
            return self.amount / Decimal("12")
        return self.amount
