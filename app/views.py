import os
from typing import Any

from plain.auth.views import AuthView
from plain.http import Response
from plain.passwords.views import (
    PasswordChangeView,
    PasswordLoginView,
    PasswordSignupView,
)
from plain.views import RedirectView, TemplateView, View


# An example of a base view that can be used on almost all app views,
# to require login, set HTML title, and share other common functionality.
class BaseView(AuthView, TemplateView):
    html_title = ""

    def get_template_context(self) -> dict[str, Any]:
        context = super().get_template_context()
        context["html_title"] = self.get_html_title()
        return context

    def get_html_title(self) -> str:
        return self.html_title


class IndexView(RedirectView):
    url = "/budget/"


class ExamplePrivateView(BaseView):
    template_name = "private.html"
    html_title = "Private"
    login_required = True


class LoginView(BaseView, PasswordLoginView):
    template_name = "login.html"
    login_required = False
    html_title = "Log in"


class SignupView(BaseView, PasswordSignupView):
    template_name = "signup.html"
    html_title = "Sign up"
    login_required = False


class ServiceWorkerView(View):
    def get(self) -> Response:
        sw_path = os.path.join(os.path.dirname(__file__), "assets", "sw.js")
        with open(sw_path) as f:
            content = f.read()
        response = Response(content, content_type="application/javascript")
        response.headers["Service-Worker-Allowed"] = "/"
        return response


class SettingsView(BaseView, PasswordChangeView):
    template_name = "settings.html"
    html_title = "Settings"
    success_url = "/settings/"
