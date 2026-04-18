from plain.urls import Router, path

from . import views


class BudgetRouter(Router):
    namespace = "budget"
    urls = [
        path("", views.DashboardView, name="dashboard"),
        # Purchases
        path("purchases/", views.PurchaseListView, name="purchases"),
        path("purchases/new/", views.PurchaseCreateView, name="purchase-create"),
        path(
            "purchases/<int:pk>/edit/", views.PurchaseUpdateView, name="purchase-edit"
        ),
        path(
            "purchases/<int:pk>/delete/",
            views.PurchaseDeleteView,
            name="purchase-delete",
        ),
        # Recurring Expenses
        path(
            "recurring-expenses/",
            views.RecurringExpenseListView,
            name="recurring-expenses",
        ),
        path(
            "recurring-expenses/new/",
            views.RecurringExpenseCreateView,
            name="recurring-expense-create",
        ),
        path(
            "recurring-expenses/<int:pk>/edit/",
            views.RecurringExpenseUpdateView,
            name="recurring-expense-edit",
        ),
        path(
            "recurring-expenses/<int:pk>/delete/",
            views.RecurringExpenseDeleteView,
            name="recurring-expense-delete",
        ),
        # Recurring Income
        path(
            "recurring-income/", views.RecurringIncomeListView, name="recurring-income"
        ),
        path(
            "recurring-income/new/",
            views.RecurringIncomeCreateView,
            name="recurring-income-create",
        ),
        path(
            "recurring-income/<int:pk>/edit/",
            views.RecurringIncomeUpdateView,
            name="recurring-income-edit",
        ),
        path(
            "recurring-income/<int:pk>/delete/",
            views.RecurringIncomeDeleteView,
            name="recurring-income-delete",
        ),
    ]
