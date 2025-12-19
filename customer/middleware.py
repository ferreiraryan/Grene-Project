# customer/middleware.py
from django.shortcuts import redirect
from django.contrib import messages


class DemoReadonlyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.session.get("is_demo") and request.method != "GET":
            messages.info(
                request,
                "Você está no modo demo. Para testar ações reais, entre com sua conta.",
            )

            return redirect(request.META.get("HTTP_REFERER", "/"))
        return self.get_response(request)
