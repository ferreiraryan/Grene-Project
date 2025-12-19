from django.contrib.auth.mixins import AccessMixin
from django.shortcuts import redirect
from django.urls import reverse
from customer.demo_utils import (
    is_demo,
    demo_block_writes,
)  # Importe suas funções do utils


class CustomerOrDemoRequiredMixin(AccessMixin):
    """
    Mixin que permite acesso se o usuário estiver logado
    OU se a sessão estiver em modo Demo.
    """

    def dispatch(self, request, *args, **kwargs):
        # 1. Se for demo, permite o acesso direto
        if is_demo(request):
            return super(AccessMixin, self).dispatch(request, *args, **kwargs)

        # 2. Se não for demo, verifica autenticação normal
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        return super().dispatch(request, *args, **kwargs)


class DemoBlockWritesMixin:
    """
    Mixin para bloquear métodos de escrita (POST, PUT, DELETE)
    se estiver em modo Demo.
    """

    def dispatch(self, request, *args, **kwargs):
        # Se for POST/PUT/DELETE/PATCH e estiver em demo...
        if request.method in ["POST", "PUT", "DELETE", "PATCH"] and is_demo(request):
            # Retorna o bloqueio definido no utils
            response = demo_block_writes(request)
            if response:
                return response

        return super().dispatch(request, *args, **kwargs)
