# customer/views_demo.py
from django.shortcuts import redirect
from django.urls import reverse


def demo_enter(request):
    request.session["is_demo"] = True
    request.session["demo_customer_slug"] = "demo"

    from django.contrib.auth import logout

    if request.user.is_authenticated:
        logout(request)
    return redirect(reverse("customer:index"))


def demo_exit(request):
    request.session.pop("is_demo", None)
    request.session.pop("demo_customer_slug", None)
    return redirect(reverse("customer:login"))  # ou home
