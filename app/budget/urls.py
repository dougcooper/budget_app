from plain.urls import Router, path

from . import views


class BudgetRouter(Router):
    namespace = "budget"
    urls = [
        path("", views.DashboardView, name="dashboard"),
        # Purchases
        path("purchases/", views.PurchaseListView, name="purchases"),
        path("purchases/export/", views.PurchaseExportView, name="purchase-export"),
        path("purchases/import/", views.PurchaseImportView, name="purchase-import"),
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
            "recurring-expenses/<int:pk>/",
            views.RecurringExpenseDetailView,
            name="recurring-expense-detail",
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
        path(
            "recurring-expenses/<int:pk>/history/new/",
            views.RecurringExpenseHistoryCreateView,
            name="recurring-expense-history-create",
        ),
        path(
            "recurring-expenses/<int:pk>/history/import/",
            views.RecurringExpenseHistoryImportView,
            name="recurring-expense-history-import",
        ),
        path(
            "recurring-expenses/<int:pk>/history/<int:history_pk>/edit/",
            views.RecurringExpenseHistoryUpdateView,
            name="recurring-expense-history-edit",
        ),
        path(
            "recurring-expenses/<int:pk>/history/<int:history_pk>/delete/",
            views.RecurringExpenseHistoryDeleteView,
            name="recurring-expense-history-delete",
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
        # Categories
        path("categories/", views.CategoryListView, name="categories"),
        path("categories/new/", views.CategoryCreateView, name="category-create"),
        path(
            "categories/quick-create/",
            views.CategoryQuickCreateView,
            name="category-quick-create",
        ),
        path("categories/<int:pk>/", views.CategoryDetailView, name="category-detail"),
        path(
            "categories/<int:pk>/edit/", views.CategoryUpdateView, name="category-edit"
        ),
        path(
            "categories/<int:pk>/delete/",
            views.CategoryDeleteView,
            name="category-delete",
        ),
        # Tags
        path("tags/", views.TagListView, name="tags"),
        path("tags/new/", views.TagCreateView, name="tag-create"),
        path(
            "tags/quick-create/",
            views.TagQuickCreateView,
            name="tag-quick-create",
        ),
        path("tags/<int:pk>/", views.TagDetailView, name="tag-detail"),
        path("tags/<int:pk>/edit/", views.TagUpdateView, name="tag-edit"),
        path(
            "tags/<int:pk>/delete/",
            views.TagDeleteView,
            name="tag-delete",
        ),
        # Stores
        path("stores/", views.StoreListView, name="stores"),
        path("stores/new/", views.StoreCreateView, name="store-create"),
        path(
            "stores/quick-create/",
            views.StoreQuickCreateView,
            name="store-quick-create",
        ),
        path("stores/<int:pk>/", views.StoreDetailView, name="store-detail"),
        path("stores/<int:pk>/edit/", views.StoreUpdateView, name="store-edit"),
        path(
            "stores/<int:pk>/delete/",
            views.StoreDeleteView,
            name="store-delete",
        ),
    ]
