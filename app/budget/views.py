from __future__ import annotations

import csv
import datetime
import io
import json
from decimal import Decimal, InvalidOperation
from typing import Any, cast

from plain.auth.views import AuthView
from plain.forms import ValidationError
from plain.http import RedirectResponse, Request, Response
from plain.postgres.forms import ModelForm, ModelMultipleChoiceField
from plain.views import CreateView, DeleteView, ListView, TemplateView, UpdateView

from .models import (
    Category,
    Purchase,
    RecurringExpense,
    RecurringExpenseAmountHistory,
    RecurringIncome,
    Store,
    Tag,
)

PURCHASES_URL = "/budget/purchases/"
RECURRING_EXPENSES_URL = "/budget/recurring-expenses/"
RECURRING_INCOME_URL = "/budget/recurring-income/"
CATEGORIES_URL = "/budget/categories/"
TAGS_URL = "/budget/tags/"
STORES_URL = "/budget/stores/"


def _is_htmx(request: Request) -> bool:
    return request.headers.get("HX-Request") == "true"


def _htmx_redirect(url: str) -> Response:
    response = Response("")
    response.headers["HX-Redirect"] = url
    return response


class BudgetBaseView(AuthView, TemplateView):
    login_required = True

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["html_title"] = getattr(self, "html_title", "Budget")
        return context


class CategoryContextMixin:
    """Add all categories to template context for FK select fields."""

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()  # type: ignore[misc]
        context["categories"] = Category.query.all()
        return context


class TagContextMixin:
    """Add all tags to template context for M2M select fields."""

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()  # type: ignore[misc]
        context["tags"] = Tag.query.all()
        return context


class StoreContextMixin:
    """Add all stores to template context for FK select fields."""

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()  # type: ignore[misc]
        context["stores"] = Store.query.all()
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

        monthly_budget = total_monthly_income - total_monthly_expenses
        monthly_cash_remaining = [
            max(Decimal("0"), monthly_budget - monthly_spending[i]) for i in range(12)
        ]

        context.update(
            {
                "months_json": json.dumps(months),
                "spending_json": json.dumps([float(v) for v in monthly_spending]),
                "cash_remaining_json": json.dumps(
                    [float(v) for v in monthly_cash_remaining]
                ),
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
    tags = ModelMultipleChoiceField(queryset=Tag.query.all(), required=False)

    class Meta:
        model = Purchase
        fields = ["description", "amount", "date", "category", "store"]


class PurchaseListView(BudgetBaseView, ListView):
    template_name = "budget/purchase_list.html"
    html_title = "Purchases"

    def get_objects(self) -> Any:
        return Purchase.query.order_by("-date", "-created_at")


class PurchaseCreateView(
    TagContextMixin, CategoryContextMixin, StoreContextMixin, BudgetBaseView, CreateView
):
    template_name = "budget/purchase_form.html"
    modal_template_name = "budget/purchase_form_modal.html"
    html_title = "Add Purchase"
    form_class = PurchaseForm
    success_url = PURCHASES_URL

    def form_valid(self, form: Any) -> Any:
        response = super().form_valid(form)
        self.object.tags.set(form.cleaned_data.get("tags", []))  # type: ignore[union-attr]
        return response

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(PURCHASES_URL)
            return response
        return super().post(*args, **kwargs)


class PurchaseUpdateView(
    TagContextMixin, CategoryContextMixin, StoreContextMixin, BudgetBaseView, UpdateView
):
    template_name = "budget/purchase_form.html"
    modal_template_name = "budget/purchase_form_modal.html"
    html_title = "Edit Purchase"
    form_class = PurchaseForm
    success_url = PURCHASES_URL

    def get_object(self) -> Purchase:
        return cast(Purchase, Purchase.query.get(id=self.url_kwargs["pk"]))

    def get_form_kwargs(self) -> dict[str, Any]:
        kwargs = super().get_form_kwargs()
        obj = self.get_object()
        kwargs.setdefault("initial", {})["tags"] = [
            t.id for t in obj.tags.get_queryset()
        ]  # type: ignore[union-attr]
        return kwargs

    def form_valid(self, form: Any) -> Any:
        response = super().form_valid(form)
        self.object.tags.set(form.cleaned_data.get("tags", []))  # type: ignore[union-attr]
        return response

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(PURCHASES_URL)
            return response
        return super().post(*args, **kwargs)


class PurchaseDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/purchase_confirm_delete.html"
    modal_template_name = "budget/purchase_confirm_delete_modal.html"
    html_title = "Delete Purchase"
    success_url = PURCHASES_URL

    def get_object(self) -> Purchase:
        return cast(Purchase, Purchase.query.get(id=self.url_kwargs["pk"]))

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(PURCHASES_URL)
            return response
        return super().post(*args, **kwargs)


class PurchaseExportView(BudgetBaseView):
    def get(self, *args: Any, **kwargs: Any) -> Response:
        purchases = Purchase.query.order_by("-date", "-created_at")
        # Build category id→name map
        cat_map = {c.id: c.name for c in Category.query.all()}  # type: ignore[unresolved-attribute]
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["description", "amount", "date", "category", "store"])
        for p in purchases:
            writer.writerow(
                [
                    p.description,  # type: ignore[unresolved-attribute]
                    p.amount,  # type: ignore[unresolved-attribute]
                    p.date,  # type: ignore[unresolved-attribute]
                    cat_map.get(p.category_id, ""),  # type: ignore[unresolved-attribute]
                    p.store.name if p.store else "",  # type: ignore[unresolved-attribute]
                ]
            )
        response = Response(
            buf.getvalue(),
            content_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="purchases.csv"'},
        )
        return response


class PurchaseImportView(BudgetBaseView):
    template_name = "budget/purchase_import.html"
    html_title = "Import Purchases"

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context.update(getattr(self, "_extra_context", {}))
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        self._extra_context = {"errors": [], "created": 0, "error": None}
        return Response(self.render_template())

    def post(self, *args: Any, **kwargs: Any) -> Response:
        file = self.request.files.get("csv_file")
        if not file:
            self._extra_context = {"error": "No file uploaded."}
            return Response(self.render_template())

        errors = []
        created = 0
        text = file.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))

        # Build name→id map for categories and stores
        cat_name_map = {c.name.lower(): c.id for c in Category.query.all()}  # type: ignore[unresolved-attribute]
        store_name_map = {s.name.lower(): s.id for s in Store.query.all()}  # type: ignore[unresolved-attribute]

        for i, row in enumerate(reader, start=2):
            try:
                description = row.get("description", "").strip()
                amount = Decimal(row.get("amount", "").strip())
                date = datetime.date.fromisoformat(row.get("date", "").strip())
                category_name = row.get("category", "").strip()
                store_name = row.get("store", "").strip()
                if not description:
                    raise ValueError("description required")
                category_id = cat_name_map.get(category_name.lower())
                if category_id is None:
                    raise ValueError(f"unknown category '{category_name}'")
                store_id = (
                    store_name_map.get(store_name.lower()) if store_name else None
                )
                Purchase.query.create(
                    description=description,
                    amount=amount,
                    date=date,
                    category_id=category_id,
                    store_id=store_id,
                )
                created += 1
            except (InvalidOperation, ValueError, KeyError) as e:
                errors.append(f"Row {i}: {e}")

        if errors:
            self._extra_context = {"errors": errors, "created": created}
            return Response(self.render_template())
        return RedirectResponse(PURCHASES_URL)


# --- Recurring Expenses ---


class RecurringExpenseForm(ModelForm):
    tags = ModelMultipleChoiceField(queryset=Tag.query.all(), required=False)

    class Meta:
        model = RecurringExpense
        fields = ["name", "amount", "frequency", "category", "due_day", "due_month"]

    def clean(self) -> dict:
        cleaned = super().clean()
        due_day = cleaned.get("due_day")
        due_month = cleaned.get("due_month")
        if due_day is not None and not (1 <= due_day <= 31):
            self.add_error("due_day", ValidationError("Must be between 1 and 31."))
        if due_month is not None and not (1 <= due_month <= 12):
            self.add_error("due_month", ValidationError("Must be between 1 and 12."))
        return cleaned


class RecurringExpenseListView(BudgetBaseView, ListView):
    template_name = "budget/recurring_expense_list.html"
    html_title = "Recurring Expenses"

    def get_objects(self) -> Any:
        return RecurringExpense.query.all()

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["monthly_total"] = sum(e.monthly_amount for e in context["objects"])
        return context


class RecurringExpenseCreateView(
    TagContextMixin, CategoryContextMixin, BudgetBaseView, CreateView
):
    template_name = "budget/recurring_expense_form.html"
    modal_template_name = "budget/recurring_expense_form_modal.html"
    html_title = "Add Recurring Expense"
    form_class = RecurringExpenseForm
    success_url = RECURRING_EXPENSES_URL

    def form_valid(self, form: Any) -> Any:
        response = super().form_valid(form)
        self.object.tags.set(form.cleaned_data.get("tags", []))  # type: ignore[union-attr]
        return response

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(RECURRING_EXPENSES_URL)
            return response
        return super().post(*args, **kwargs)


class RecurringExpenseUpdateView(
    TagContextMixin, CategoryContextMixin, BudgetBaseView, UpdateView
):
    template_name = "budget/recurring_expense_form.html"
    modal_template_name = "budget/recurring_expense_form_modal.html"
    html_title = "Edit Recurring Expense"
    form_class = RecurringExpenseForm
    success_url = RECURRING_EXPENSES_URL

    def get_object(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )

    def get_form_kwargs(self) -> dict[str, Any]:
        kwargs = super().get_form_kwargs()
        obj = self.get_object()
        kwargs.setdefault("initial", {})["tags"] = [
            t.id for t in obj.tags.get_queryset()
        ]  # type: ignore[union-attr]
        return kwargs

    def form_valid(self, form: Any) -> Any:
        old_amount = self.get_object().amount
        response = super().form_valid(form)
        self.object.tags.set(form.cleaned_data.get("tags", []))  # type: ignore[union-attr]
        new_amount = form.cleaned_data.get("amount")
        if new_amount is not None and new_amount != old_amount:
            log_history = self.request.form_data.get("log_amount_history") == "1"
            effective_from_str = self.request.form_data.get(
                "history_effective_from", ""
            )
            note = self.request.form_data.get("history_note", "")
            if log_history:
                try:
                    effective_from = (
                        datetime.date.fromisoformat(effective_from_str)
                        if effective_from_str
                        else datetime.date.today()
                    )
                except ValueError:
                    effective_from = datetime.date.today()
                RecurringExpenseAmountHistory.query.create(
                    expense=self.object,
                    amount=new_amount,
                    effective_from=effective_from,
                    note=note,
                )
        return response

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(RECURRING_EXPENSES_URL)
            return response
        return super().post(*args, **kwargs)


class RecurringExpenseDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/recurring_expense_confirm_delete.html"
    modal_template_name = "budget/recurring_expense_confirm_delete_modal.html"
    html_title = "Delete Recurring Expense"
    success_url = RECURRING_EXPENSES_URL

    def get_object(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(RECURRING_EXPENSES_URL)
            return response
        return super().post(*args, **kwargs)


# --- Recurring Expense Detail + Amount History ---


class RecurringExpenseDetailView(BudgetBaseView, TemplateView):
    template_name = "budget/recurring_expense_detail.html"
    html_title = "Recurring Expense"

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        expense = cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )
        history = list(RecurringExpenseAmountHistory.query.filter(expense=expense))
        chart_data: list[dict[str, Any]] = []
        if len(history) >= 2:
            chart_data = [
                {"x": str(h.effective_from), "y": float(h.amount)}
                for h in reversed(history)
            ]
        context["expense"] = expense
        context["history"] = history
        context["chart_data"] = json.dumps(chart_data)
        return context


class RecurringExpenseHistoryForm(ModelForm):
    class Meta:
        model = RecurringExpenseAmountHistory
        fields = ["amount", "effective_from", "note"]


class RecurringExpenseHistoryCreateView(BudgetBaseView, TemplateView):
    template_name = "budget/recurring_expense_history_form.html"
    html_title = "Log Amount Change"

    def get_expense(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )

    def get_template_names(self) -> list[str]:
        if _is_htmx(self.request):
            return ["budget/recurring_expense_history_form_modal.html"]
        return [self.template_name]

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["expense"] = self.get_expense()
        context["form"] = getattr(
            self,
            "_form",
            RecurringExpenseHistoryForm(
                request=self.request,
                initial={"effective_from": datetime.date.today()},
            ),
        )
        return context

    def post(self, *args: Any, **kwargs: Any) -> Response:
        expense = self.get_expense()
        form = RecurringExpenseHistoryForm(request=self.request)
        if form.is_valid():
            history = form.save(commit=False)
            history.expense = expense
            history.save()
            expense.amount = history.amount
            expense.save()
            detail_url = f"/budget/recurring-expenses/{expense.id}/"
            if _is_htmx(self.request):
                return _htmx_redirect(detail_url)
            return RedirectResponse(detail_url)
        self._form = form  # type: ignore[attr-defined]
        return Response(self.render_template())

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())


class RecurringExpenseHistoryUpdateView(BudgetBaseView, TemplateView):
    template_name = "budget/recurring_expense_history_form.html"
    html_title = "Edit Amount History Entry"

    def get_expense(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )

    def get_history(self) -> RecurringExpenseAmountHistory:
        return cast(
            RecurringExpenseAmountHistory,
            RecurringExpenseAmountHistory.query.get(id=self.url_kwargs["history_pk"]),
        )

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["expense"] = self.get_expense()
        history_entry = self.get_history()
        context["history_entry"] = history_entry
        context["form"] = getattr(
            self,
            "_form",
            RecurringExpenseHistoryForm(request=self.request, instance=history_entry),
        )
        return context

    def post(self, *args: Any, **kwargs: Any) -> Response:
        expense = self.get_expense()
        history_entry = self.get_history()
        form = RecurringExpenseHistoryForm(request=self.request, instance=history_entry)
        if form.is_valid():
            form.save()
            detail_url = f"/budget/recurring-expenses/{expense.id}/"
            if _is_htmx(self.request):
                return _htmx_redirect(detail_url)
            return RedirectResponse(detail_url)
        self._form = form  # type: ignore[attr-defined]
        return Response(self.render_template())

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())


class RecurringExpenseHistoryDeleteView(BudgetBaseView, TemplateView):
    template_name = "budget/recurring_expense_history_confirm_delete.html"
    html_title = "Delete Amount History Entry"

    def get_expense(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )

    def get_history(self) -> RecurringExpenseAmountHistory:
        return cast(
            RecurringExpenseAmountHistory,
            RecurringExpenseAmountHistory.query.get(id=self.url_kwargs["history_pk"]),
        )

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["expense"] = self.get_expense()
        context["history_entry"] = self.get_history()
        return context

    def post(self, *args: Any, **kwargs: Any) -> Response:
        expense = self.get_expense()
        self.get_history().delete()
        detail_url = f"/budget/recurring-expenses/{expense.id}/"
        if _is_htmx(self.request):
            return _htmx_redirect(detail_url)
        return RedirectResponse(detail_url)

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())


class RecurringExpenseHistoryImportView(BudgetBaseView, TemplateView):
    template_name = "budget/recurring_expense_history_import.html"
    html_title = "Import Amount History"

    def get_expense(self) -> RecurringExpense:
        return cast(
            RecurringExpense, RecurringExpense.query.get(id=self.url_kwargs["pk"])
        )

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["expense"] = self.get_expense()
        context.update(getattr(self, "_extra_context", {}))
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        self._extra_context = {"errors": [], "created": 0, "error": None}  # type: ignore[attr-defined]
        return Response(self.render_template())

    def post(self, *args: Any, **kwargs: Any) -> Response:
        expense = self.get_expense()
        file = self.request.files.get("csv_file")
        if not file:
            self._extra_context = {
                "error": "No file uploaded.",
                "errors": [],
                "created": 0,
            }  # type: ignore[attr-defined]
            return Response(self.render_template())

        errors: list[str] = []
        created = 0
        text = file.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))

        for i, row in enumerate(reader, start=2):
            try:
                amount = Decimal(row.get("amount", "").strip())
                effective_from = datetime.date.fromisoformat(
                    row.get("effective_from", "").strip()
                )
                note = row.get("note", "").strip()
                RecurringExpenseAmountHistory.query.create(
                    expense=expense,
                    amount=amount,
                    effective_from=effective_from,
                    note=note,
                )
                created += 1
            except (InvalidOperation, ValueError, KeyError) as e:
                errors.append(f"Row {i}: {e}")

        detail_url = f"/budget/recurring-expenses/{expense.id}/"
        if errors:
            self._extra_context = {"errors": errors, "created": created}  # type: ignore[attr-defined]
            return Response(self.render_template())
        return RedirectResponse(detail_url)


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

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["monthly_total"] = sum(i.monthly_amount for i in context["objects"])
        return context


class RecurringIncomeCreateView(BudgetBaseView, CreateView):
    template_name = "budget/recurring_income_form.html"
    modal_template_name = "budget/recurring_income_form_modal.html"
    html_title = "Add Recurring Income"
    form_class = RecurringIncomeForm
    success_url = RECURRING_INCOME_URL

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(RECURRING_INCOME_URL)
            return response
        return super().post(*args, **kwargs)


class RecurringIncomeUpdateView(BudgetBaseView, UpdateView):
    template_name = "budget/recurring_income_form.html"
    modal_template_name = "budget/recurring_income_form_modal.html"
    html_title = "Edit Recurring Income"
    form_class = RecurringIncomeForm
    success_url = RECURRING_INCOME_URL

    def get_object(self) -> RecurringIncome:
        return cast(
            RecurringIncome, RecurringIncome.query.get(id=self.url_kwargs["pk"])
        )

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(RECURRING_INCOME_URL)
            return response
        return super().post(*args, **kwargs)


class RecurringIncomeDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/recurring_income_confirm_delete.html"
    modal_template_name = "budget/recurring_income_confirm_delete_modal.html"
    html_title = "Delete Recurring Income"
    success_url = RECURRING_INCOME_URL

    def get_object(self) -> RecurringIncome:
        return cast(
            RecurringIncome, RecurringIncome.query.get(id=self.url_kwargs["pk"])
        )

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(RECURRING_INCOME_URL)
            return response
        return super().post(*args, **kwargs)


# --- Categories ---


class CategoryForm(ModelForm):
    class Meta:
        model = Category
        fields = ["name"]


class CategoryListView(BudgetBaseView, ListView):
    template_name = "budget/category_list.html"
    html_title = "Categories"

    def get_objects(self) -> Any:
        return Category.query.all()

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        categories = context["objects"]
        category_map = {c.id: c.name for c in categories}  # type: ignore[unresolved-attribute]
        category_totals: dict[str, Decimal] = {c.name: Decimal("0") for c in categories}  # type: ignore[unresolved-attribute]
        current_year = datetime.date.today().year
        for p in Purchase.query.filter(date__year=current_year):
            cat_name = category_map.get(p.category_id, "Unknown")  # type: ignore[unresolved-attribute]
            if cat_name not in category_totals:
                category_totals[cat_name] = Decimal("0")
            category_totals[cat_name] += p.amount  # type: ignore[unresolved-attribute]
        for e in RecurringExpense.query.all():
            cat_name = category_map.get(e.category_id, "Unknown")  # type: ignore[unresolved-attribute]
            if cat_name not in category_totals:
                category_totals[cat_name] = Decimal("0")
            category_totals[cat_name] += e.monthly_amount  # type: ignore[unresolved-attribute]
        category_totals = {k: v for k, v in category_totals.items() if v > 0}
        context["category_labels_json"] = json.dumps(list(category_totals.keys()))
        context["category_amounts_json"] = json.dumps(
            [float(v) for v in category_totals.values()]
        )
        context["current_year"] = current_year
        return context


class CategoryDetailView(BudgetBaseView):
    template_name = "budget/category_detail.html"

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        category = cast(Category, Category.query.get(id=self.url_kwargs["pk"]))
        purchases = Purchase.query.filter(category=category).order_by(
            "-date", "-created_at"
        )
        expenses = RecurringExpense.query.filter(category=category)
        purchase_total = sum(p.amount for p in purchases)  # type: ignore[unresolved-attribute]
        context["category"] = category
        context["purchases"] = purchases
        context["expenses"] = expenses
        context["purchase_total"] = purchase_total
        context["html_title"] = f"Category: {category.name}"
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())


class CategoryCreateView(BudgetBaseView, CreateView):
    template_name = "budget/category_form.html"
    modal_template_name = "budget/category_form_modal.html"
    html_title = "Add Category"
    form_class = CategoryForm
    success_url = CATEGORIES_URL

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(CATEGORIES_URL)
            return response
        return super().post(*args, **kwargs)


class CategoryUpdateView(BudgetBaseView, UpdateView):
    template_name = "budget/category_form.html"
    modal_template_name = "budget/category_form_modal.html"
    html_title = "Edit Category"
    form_class = CategoryForm
    success_url = CATEGORIES_URL

    def get_object(self) -> Category:
        return cast(Category, Category.query.get(id=self.url_kwargs["pk"]))

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(CATEGORIES_URL)
            return response
        return super().post(*args, **kwargs)


class CategoryDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/category_confirm_delete.html"
    modal_template_name = "budget/category_confirm_delete_modal.html"
    html_title = "Delete Category"
    success_url = CATEGORIES_URL

    def get_object(self) -> Category:
        return cast(Category, Category.query.get(id=self.url_kwargs["pk"]))

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(CATEGORIES_URL)
            return response
        return super().post(*args, **kwargs)


class CategoryQuickCreateView(BudgetBaseView):
    """Inline category creation for use inside purchase/expense modals."""

    template_name = "budget/category_quick_create.html"
    html_title = "Add Category"
    login_required = True

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["form"] = CategoryForm(request=self.request)
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())

    def post(self, *args: Any, **kwargs: Any) -> Response:
        form = CategoryForm(request=self.request)
        if form.is_valid():
            category = form.save()
            import json as _json

            return Response(
                _json.dumps({"id": category.id, "name": category.name}),
                content_type="application/json",
            )
        context = self.get_template_context()
        context["form"] = form
        return Response(self.render_template())


# --- Tags ---


class TagForm(ModelForm):
    class Meta:
        model = Tag
        fields = ["name"]


class TagListView(BudgetBaseView, ListView):
    template_name = "budget/tag_list.html"
    html_title = "Tags"

    def get_objects(self) -> Any:
        return Tag.query.all()

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        tags = context["objects"]
        tag_totals: dict[str, Decimal] = {t.name: Decimal("0") for t in tags}  # type: ignore[unresolved-attribute]
        current_year = datetime.date.today().year
        for t in tags:
            total = Decimal("0")
            for p in Purchase.query.filter(purchasetag__tag=t, date__year=current_year):  # type: ignore[unresolved-attribute]
                total += p.amount  # type: ignore[unresolved-attribute]
            for e in RecurringExpense.query.filter(recurringexpensetag__tag=t):  # type: ignore[unresolved-attribute]
                total += e.monthly_amount  # type: ignore[unresolved-attribute]
            tag_totals[t.name] = total  # type: ignore[unresolved-attribute]
        tag_totals = {k: v for k, v in tag_totals.items() if v > 0}
        context["tag_labels_json"] = json.dumps(list(tag_totals.keys()))
        context["tag_amounts_json"] = json.dumps(
            [float(v) for v in tag_totals.values()]
        )
        context["current_year"] = current_year
        return context


class TagDetailView(BudgetBaseView):
    template_name = "budget/tag_detail.html"

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        tag = cast(Tag, Tag.query.get(id=self.url_kwargs["pk"]))
        purchases = Purchase.query.filter(purchasetag__tag=tag)  # type: ignore[unresolved-attribute]
        expenses = RecurringExpense.query.filter(recurringexpensetag__tag=tag)  # type: ignore[unresolved-attribute]
        purchase_total = sum(p.amount for p in purchases)  # type: ignore[unresolved-attribute]
        context["tag"] = tag
        context["purchases"] = purchases
        context["expenses"] = expenses
        context["purchase_total"] = purchase_total
        context["html_title"] = f"Tag: {tag.name}"
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())


class TagCreateView(BudgetBaseView, CreateView):
    template_name = "budget/tag_form.html"
    modal_template_name = "budget/tag_form_modal.html"
    html_title = "Add Tag"
    form_class = TagForm
    success_url = TAGS_URL

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(TAGS_URL)
            return response
        return super().post(*args, **kwargs)


class TagUpdateView(BudgetBaseView, UpdateView):
    template_name = "budget/tag_form.html"
    modal_template_name = "budget/tag_form_modal.html"
    html_title = "Edit Tag"
    form_class = TagForm
    success_url = TAGS_URL

    def get_object(self) -> Tag:
        return cast(Tag, Tag.query.get(id=self.url_kwargs["pk"]))

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(TAGS_URL)
            return response
        return super().post(*args, **kwargs)


class TagDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/tag_confirm_delete.html"
    modal_template_name = "budget/tag_confirm_delete_modal.html"
    html_title = "Delete Tag"
    success_url = TAGS_URL

    def get_object(self) -> Tag:
        return cast(Tag, Tag.query.get(id=self.url_kwargs["pk"]))

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(TAGS_URL)
            return response
        return super().post(*args, **kwargs)


class TagQuickCreateView(BudgetBaseView):
    """Inline tag creation for use inside purchase/expense modals."""

    template_name = "budget/tag_quick_create.html"
    html_title = "Add Tag"
    login_required = True

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["form"] = TagForm(request=self.request)
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())

    def post(self, *args: Any, **kwargs: Any) -> Response:
        form = TagForm(request=self.request)
        if form.is_valid():
            tag = form.save()
            # Append new pill to #tag-checkboxes and mark it selected
            new_pill = (
                f'<label class="tag is-medium" '
                f'style="cursor:pointer;user-select:none;background:#485fc7;color:#fff;" '
                f"onclick=\"var cb=this.querySelector('input');cb.checked=!cb.checked;"
                f"this.style.background=cb.checked?'#485fc7':'#f0f0f0';"
                f"this.style.color=cb.checked?'#fff':'#363636';\">"
                f'<input type="checkbox" name="tags" value="{tag.id}" checked style="display:none;"> {tag.name}'
                f"</label>"
            )
            oob = f'<span hx-swap-oob="beforeend:#tag-checkboxes">{new_pill}</span>'
            return Response(oob)
        context = self.get_template_context()
        context["form"] = form
        return Response(self.render_template())


# --- Stores ---


class StoreForm(ModelForm):
    class Meta:
        model = Store
        fields = ["name"]


class StoreListView(BudgetBaseView, ListView):
    template_name = "budget/store_list.html"
    html_title = "Stores"

    def get_objects(self) -> Any:
        return Store.query.all()

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        stores = context["objects"]
        store_totals: dict[str, Decimal] = {s.name: Decimal("0") for s in stores}
        current_year = datetime.date.today().year
        for s in stores:
            total = Decimal("0")
            for p in Purchase.query.filter(store=s, date__year=current_year):
                total += p.amount  # type: ignore[unresolved-attribute]
            store_totals[s.name] = total
        store_totals = {k: v for k, v in store_totals.items() if v > 0}
        context["store_labels_json"] = json.dumps(list(store_totals.keys()))
        context["store_amounts_json"] = json.dumps(
            [float(v) for v in store_totals.values()]
        )
        context["current_year"] = current_year
        return context


class StoreDetailView(BudgetBaseView):
    template_name = "budget/store_detail.html"

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        store = cast(Store, Store.query.get(id=self.url_kwargs["pk"]))
        purchases = Purchase.query.filter(store=store).order_by("-date", "-created_at")
        purchase_total = sum(p.amount for p in purchases)  # type: ignore[unresolved-attribute]
        context["store"] = store
        context["purchases"] = purchases
        context["purchase_total"] = purchase_total
        context["html_title"] = f"Store: {store.name}"
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())


class StoreCreateView(BudgetBaseView, CreateView):
    template_name = "budget/store_form.html"
    modal_template_name = "budget/store_form_modal.html"
    html_title = "Add Store"
    form_class = StoreForm
    success_url = STORES_URL

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(STORES_URL)
            return response
        return super().post(*args, **kwargs)


class StoreUpdateView(BudgetBaseView, UpdateView):
    template_name = "budget/store_form.html"
    modal_template_name = "budget/store_form_modal.html"
    html_title = "Edit Store"
    form_class = StoreForm
    success_url = STORES_URL

    def get_object(self) -> Store:
        return cast(Store, Store.query.get(id=self.url_kwargs["pk"]))

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(STORES_URL)
            return response
        return super().post(*args, **kwargs)


class StoreDeleteView(BudgetBaseView, DeleteView):
    template_name = "budget/store_confirm_delete.html"
    modal_template_name = "budget/store_confirm_delete_modal.html"
    html_title = "Delete Store"
    success_url = STORES_URL

    def get_object(self) -> Store:
        return cast(Store, Store.query.get(id=self.url_kwargs["pk"]))

    def get(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            self.template_name = self.modal_template_name
        return super().get(*args, **kwargs)

    def post(self, *args: Any, **kwargs: Any) -> Response:
        if _is_htmx(self.request):
            response = super().post(*args, **kwargs)
            if isinstance(response, RedirectResponse):
                return _htmx_redirect(STORES_URL)
            return response
        return super().post(*args, **kwargs)


class StoreQuickCreateView(BudgetBaseView):
    """Inline store creation for use inside purchase modals."""

    template_name = "budget/store_quick_create.html"
    html_title = "Add Store"
    login_required = True

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["form"] = StoreForm(request=self.request)
        return context

    def get(self, *args: Any, **kwargs: Any) -> Response:
        return Response(self.render_template())

    def post(self, *args: Any, **kwargs: Any) -> Response:
        form = StoreForm(request=self.request)
        if form.is_valid():
            store = form.save()
            import json as _json

            return Response(
                _json.dumps({"id": store.id, "name": store.name}),
                content_type="application/json",
            )
        context = self.get_template_context()
        context["form"] = form
        return Response(self.render_template())
