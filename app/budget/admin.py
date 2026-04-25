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

from .models import Category, Purchase, RecurringExpense, RecurringIncome, Store


class PurchaseForm(ModelForm):
    class Meta:
        model = Purchase
        fields = ["description", "amount", "date", "category", "store"]


class RecurringExpenseForm(ModelForm):
    class Meta:
        model = RecurringExpense
        fields = ["name", "amount", "frequency", "category"]


class RecurringIncomeForm(ModelForm):
    class Meta:
        model = RecurringIncome
        fields = ["name", "amount", "frequency"]


@register_viewset
class PurchaseAdmin(AdminViewset):
    class ListView(AdminModelListView):
        model = Purchase
        fields = ["id", "description", "store", "amount", "date", "category"]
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


class CategoryForm(ModelForm):
    class Meta:
        model = Category
        fields = ["name"]


@register_viewset
class CategoryAdmin(AdminViewset):
    class ListView(AdminModelListView):
        model = Category
        fields = ["id", "name"]
        nav_icon = "tag"

    class DetailView(AdminModelDetailView):
        model = Category

    class CreateView(AdminModelCreateView):
        model = Category
        form_class = CategoryForm

    class UpdateView(AdminModelUpdateView):
        model = Category
        form_class = CategoryForm

    class DeleteView(AdminModelDeleteView):
        model = Category


class StoreForm(ModelForm):
    class Meta:
        model = Store
        fields = ["name"]


@register_viewset
class StoreAdmin(AdminViewset):
    class ListView(AdminModelListView):
        model = Store
        fields = ["id", "name"]
        nav_icon = "shop"

    class DetailView(AdminModelDetailView):
        model = Store

    class CreateView(AdminModelCreateView):
        model = Store
        form_class = StoreForm

    class UpdateView(AdminModelUpdateView):
        model = Store
        form_class = StoreForm

    class DeleteView(AdminModelDeleteView):
        model = Store
