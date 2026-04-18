from __future__ import annotations

import datetime
import json
from decimal import Decimal
from typing import Any, cast

from plain.auth.views import AuthView
from plain.postgres.forms import ModelForm
from plain.views import CreateView, DeleteView, ListView, TemplateView, UpdateView

from .models import Purchase, RecurringExpense, RecurringIncome

PURCHASES_URL = "/budget/purchases/"
RECURRING_EXPENSES_URL = "/budget/recurring-expenses/"
RECURRING_INCOME_URL = "/budget/recurring-income/"


class BudgetBaseView(AuthView, TemplateView):
    login_required = True

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["html_title"] = getattr(self, "html_title", "Budget")
        return context


# --- Dashboard ---


class DashboardView(BudgetBaseView):
    template_name = "budget/dashboard.html"
    html_title = "Dashboard"

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()

        today = datetime.date.today()
        current_year = today.year

        # Monthly purchases for current year
        purchases = Purchase.query.filter(date__year=current_year).order_by("date")
        monthly_spending = [Decimal("0")] * 12
        for p in purchases:
            monthly_spending[p.date.month - 1] += p.amount  # type: ignore[unresolved-attribute]

        # Monthly recurring income/expense totals
        total_monthly_income = sum(
            i.monthly_amount  # type: ignore[unresolved-attribute]
            for i in RecurringIncome.query.all()
        )
        total_monthly_expenses = sum(
            e.monthly_amount  # type: ignore[unresolved-attribute]
            for e in RecurringExpense.query.all()
        )

        # Cash remaining this month = income - recurring expenses - purchases this month
        this_month_spending = monthly_spending[today.month - 1]
        cash_remaining = (
            total_monthly_income - total_monthly_expenses - this_month_spending
        )

        months = [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ]

        context.update(
            {
                "months_json": json.dumps(months),
                "spending_json": json.dumps([float(v) for v in monthly_spending]),
                "income_line_json": json.dumps([float(total_monthly_income)] * 12),
                "total_monthly_income": total_monthly_income,
                "total_monthly_expenses": total_monthly_expenses,
                "this_month_spending": this_month_spending,
                "cash_remaining": cash_remaining,
                "current_year": current_year,
                "recent_purchases": Purchase.query.order_by("-date", "-created_at")[
                    :10
                ],
                "recurring_expenses": RecurringExpense.query.all(),
                "recurring_income": RecurringIncome.query.all(),
            }
        )
        return context


# --- Purchases ---


class PurchaseForm(ModelForm):
    class Meta:
        model = Purchase
        fields = ["description", "amount", "date", "category"]


class PurchaseListView(BudgetBaseView, ListView):
    template_name = "budget/purchase_list.html"
    html_title = "Purchases"

    def get_objects(self) -> Any:
        return Purchase.query.order_by("-date", "-created_at")


class PurchaseCreateView(BudgetBaseView, CreateView):
    template_name = "budget/purchase_form.html"
    html_title = "Add Purchase"
    form_class = PurchaseForm
    success_url = PURCHASES_URL


class PurchaseUpdateView(BudgetBaseView, UpdateView):
    template_name = "budget/purchase_form.html"
    html_title = "Edit Purchase"
    form_class = PurchaseForm
    success_url = PURCHASES_URL

    def get_object(self) -> Purchase:
        return cast(Purchase, Purchase.query.get(id=self.url_kwargs["pk"]))


class PurchaseDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/purchase_confirm_delete.html"
    html_title = "Delete Purchase"
    success_url = PURCHASES_URL

    def get_object(self) -> Purchase:
        return cast(Purchase, Purchase.query.get(id=self.url_kwargs["pk"]))


# --- Recurring Expenses ---


class RecurringExpenseForm(ModelForm):
    class Meta:
        model = RecurringExpense
        fields = ["name", "amount", "frequency"]


class RecurringExpenseListView(BudgetBaseView, ListView):
    template_name = "budget/recurring_expense_list.html"
    html_title = "Recurring Expenses"

    def get_objects(self) -> Any:
        return RecurringExpense.query.all()


class RecurringExpenseCreateView(BudgetBaseView, CreateView):
    template_name = "budget/recurring_expense_form.html"
    html_title = "Add Recurring Expense"
    form_class = RecurringExpenseForm
    success_url = RECURRING_EXPENSES_URL


class RecurringExpenseUpdateView(BudgetBaseView, UpdateView):
    template_name = "budget/recurring_expense_form.html"
    html_title = "Edit Recurring Expense"
    form_class = RecurringExpenseForm
    success_url = RECURRING_EXPENSES_URL

    def get_object(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )


class RecurringExpenseDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/recurring_expense_confirm_delete.html"
    html_title = "Delete Recurring Expense"
    success_url = RECURRING_EXPENSES_URL

    def get_object(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )


# --- Recurring Income ---


class RecurringIncomeForm(ModelForm):
    class Meta:
        model = RecurringIncome
        fields = ["name", "amount", "frequency"]


class RecurringIncomeListView(BudgetBaseView, ListView):
    template_name = "budget/recurring_income_list.html"
    html_title = "Recurring Income"

    def get_objects(self) -> Any:
        return RecurringIncome.query.all()


class RecurringIncomeCreateView(BudgetBaseView, CreateView):
    template_name = "budget/recurring_income_form.html"
    html_title = "Add Recurring Income"
    form_class = RecurringIncomeForm
    success_url = RECURRING_INCOME_URL


class RecurringIncomeUpdateView(BudgetBaseView, UpdateView):
    template_name = "budget/recurring_income_form.html"
    html_title = "Edit Recurring Income"
    form_class = RecurringIncomeForm
    success_url = RECURRING_INCOME_URL

    def get_object(self) -> RecurringIncome:
        return cast(
            RecurringIncome, RecurringIncome.query.get(id=self.url_kwargs["pk"])
        )


class RecurringIncomeDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/recurring_income_confirm_delete.html"
    html_title = "Delete Recurring Income"
    success_url = RECURRING_INCOME_URL

    def get_object(self) -> RecurringIncome:
        return cast(
            RecurringIncome, RecurringIncome.query.get(id=self.url_kwargs["pk"])
        )
