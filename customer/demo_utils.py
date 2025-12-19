from functools import wraps
from django.contrib.auth import get_user_model
from django.shortcuts import redirect
from django.urls import reverse
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import render

DEMO_EMAIL = "demo@grene.app"  # você cria esse user no seed


def is_demo(request) -> bool:
    return bool(request.session.get("is_demo"))


def get_demo_user():
    User = get_user_model()

    # Tenta buscar. Se não achar, CRIA na hora.
    user, created = User.objects.get_or_create(
        email=DEMO_EMAIL,
        defaults={
            "username": "DemoUser",  # Username obrigatório
            "first_name": "Visitante",
            "last_name": "Demo",
        },
    )

    # Se acabou de ser criado, definimos a senha e o perfil de Customer
    if created:
        user.set_password("demo123")  # Senha padrão
        user.save()

        # IMPORTANTE: Criar o perfil de Customer associado
        # Fazemos o import aqui dentro para evitar "Circular Import"
        from customer.models import Customer

        if not hasattr(user, "customer"):
            Customer.objects.create(user=user)

    return user


def get_active_user(request):
    # Se tá em demo, usa o dono demo (mesmo sem login)
    if is_demo(request):
        return get_demo_user()
    return request.user


def customer_or_demo_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if is_demo(request):
            return view_func(request, *args, **kwargs)
        if request.user.is_authenticated:
            return view_func(request, *args, **kwargs)
        return redirect(f'{reverse("customer:login")}?next={request.path}')

    return _wrapped


def demo_block_writes(request, reason="Alterações estão desativadas no modo demo."):
    # Use isso nas views que mudam estado (toggle/delete/create), porque várias suas rotas mutam via GET.
    if is_demo(request):
        # Se for endpoint JSON, devolve 403 JSON
        return render(
            request, "customer/demo_blocked.html", {"reason": reason}, status=403
        )
    return None
