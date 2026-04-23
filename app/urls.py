from plain.admin.urls import AdminRouter
from plain.assets.urls import AssetsRouter
from plain.auth.views import LogoutView
from plain.urls import Router, include, path

from . import views
from .budget.urls import BudgetRouter


class AppRouter(Router):
    namespace = ""
    urls = [
        include("assets/", AssetsRouter),
        include("admin/", AdminRouter),
        include("budget/", BudgetRouter),
        path("logout/", LogoutView, name="logout"),
        path("login/", views.LoginView, name="login"),
        path("signup/", views.SignupView, name="signup"),
        path("settings/", views.SettingsView, name="settings"),
        path("sw.js", views.ServiceWorkerView),
        path("", views.IndexView, name="index"),
    ]
