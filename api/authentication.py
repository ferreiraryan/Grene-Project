# api/authentication.py

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from customer.models import Pot  # <<-- Verifique se o import do seu model Pot está correto


class APIKeyAuthentication(BaseAuthentication):
    """
    Classe de autenticação customizada que valida uma API Key enviada
    pelo cabeçalho 'X-API-Key'.
    """

    def authenticate(self, request):
        # 1. Pega a chave do cabeçalho 'X-API-Key' da requisição
        api_key = request.headers.get("X-API-Key")

        # 2. Se nenhuma chave for fornecida, não fazemos nada.
        if not api_key:
            return None

        # 3. Tenta encontrar um dispositivo (Pot) com a chave fornecida
        try:
            pot = Pot.objects.get(api_key=api_key)
        except Pot.DoesNotExist:
            # 4. Se a chave não corresponder a nenhum dispositivo, a autenticação falha.
            raise AuthenticationFailed("Chave de API inválida ou dispositivo não encontrado.")

        # 5. Se a autenticação for bem-sucedida, retorna o usuário e o dispositivo associado.
        return (pot.owner, pot)
