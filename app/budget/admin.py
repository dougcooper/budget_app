from plain.admin.views import (
    AdminModelCreateView,
    AdminModelDeleteView,
    AdminModelDetailView,
    AdminModelListView,
    AdminModelUpdateView,
    AdminViewset,
    register_viewset,
)
from plain.postgres.forms import ModelForm

from .models import Purchase, RecurringExpense, RecurringIncome


class PurchaseForm(ModelForm):
    class Meta:
        model = Purchase
        fields = ["description", "amount", "date", "category"]


class RecurringExpenseForm(ModelForm):
    class Meta:
        model = RecurringExpense
        fields = ["name", "amount", "frequency"]


class RecurringIncomeForm(ModelForm):
    class Meta:
        model = RecurringIncome
        fields = ["name", "amount", "frequency"]


@register_viewset
class PurchaseAdmin(AdminViewset):
    class ListView(AdminModelListView):
        model = Purchase
        fields = ["id", "description", "amount", "date", "category"]
        queryset_order = ["-date"]
        nav_icon = "cart"

    class DetailView(AdminModelDetailView):
        model = Purchase

    class CreateView(AdminModelCreateView):
        model = Purchase
        form_class = PurchaseForm

    class UpdateView(AdminModelUpdateView):
        model = Purchase
        form_class = PurchaseForm

    class DeleteView(AdminModelDeleteView):
        model = Purchase


@register_viewset
class RecurringExpenseAdmin(AdminViewset):
    class ListView(AdminModelListView):
        model = RecurringExpense
        fields = ["id", "name", "amount", "frequency"]
        nav_icon = "arrow-repeat"

    class DetailView(AdminModelDetailView):
        model = RecurringExpense

    class CreateView(AdminModelCreateView):
        model = RecurringExpense
        form_class = RecurringExpenseForm

    class UpdateView(AdminModelUpdateView):
        model = RecurringExpense
        form_class = RecurringExpenseForm

    class DeleteView(AdminModelDeleteView):
        model = RecurringExpense


@register_viewset
class RecurringIncomeAdmin(AdminViewset):
    class ListView(AdminModelListView):
        model = RecurringIncome
        fields = ["id", "name", "amount", "frequency"]
        nav_icon = "cash-stack"

    class DetailView(AdminModelDetailView):
        model = RecurringIncome

    class CreateView(AdminModelCreateView):
        model = RecurringIncome
        form_class = RecurringIncomeForm

    class UpdateView(AdminModelUpdateView):
        model = RecurringIncome
        form_class = RecurringIncomeForm

    class DeleteView(AdminModelDeleteView):
        model = RecurringIncome
