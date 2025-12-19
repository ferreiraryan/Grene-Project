# api/views.py

# 1. IMPORTS ORGANIZADOS
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import (
    action,
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

# Modelos
from customer.models import Customer, Pot, PotGroup, SensorData
from plantCatalogue.models import Plant

# Autenticação e Serializers
from .authentication import APIKeyAuthentication
from .serializers import (
    PlantDetailSerializer,
    PlantSerializer,
    PotGroupSerializer,  # Adicionado
    PotSerializer,
    SensorDataAppSerializer,
    SensorDataSerializer,
)

# -----------------------------------------------------------------------------
# ViewSets (Estrutura Consolidada)
# -----------------------------------------------------------------------------


class PotViewSet(viewsets.ModelViewSet):
    """
    ViewSet completo para gerenciar os Pots do usuário, incluindo favoritos e leituras.
    """

    serializer_class = PotSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "slug"

    def get_queryset(self):
        return Pot.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    # --- AÇÕES ADICIONADAS PARA FAVORITOS ---
    @action(detail=True, methods=["post"], url_path="favorite")
    def favorite(self, request, slug=None):
        pot = self.get_object()
        request.user.customer.pots_favoritos.add(pot)
        return Response({"status": "Pot favoritado"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="unfavorite")
    def unfavorite(self, request, slug=None):
        pot = self.get_object()
        request.user.customer.pots_favoritos.remove(pot)
        return Response({"status": "Pot desfavoritado"}, status=status.HTTP_200_OK)

    # --- Ações para leituras do sensor ---
    @action(detail=True, methods=["get"], url_path="last-reading")
    def last_reading(self, request, slug=None):
        pot = self.get_object()
        last_data = SensorData.objects.filter(pot=pot).last()

        if not last_data:
            return Response(
                {"detail": "Nenhuma leitura de sensor encontrada."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = SensorDataAppSerializer(last_data)
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="readings")
    def readings(self, request, slug=None):
        pot = self.get_object()
        queryset = SensorData.objects.filter(pot=pot).order_by("-timestamp")
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = SensorDataAppSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = SensorDataAppSerializer(queryset, many=True)
        return Response(serializer.data)


class PlantViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para listar e detalhar as Plantas do catálogo.
    """

    queryset = Plant.objects.all()
    permission_classes = [AllowAny]
    lookup_field = "name"

    def get_serializer_class(self):
        if self.action == "retrieve":
            return PlantDetailSerializer
        return PlantSerializer


# --- VIEWSET ADICIONADO PARA GRUPOS DE POTS ---
class PotGroupViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar os grupos de Pots do usuário.
    """

    serializer_class = PotGroupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PotGroup.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"], url_path="add-pot")
    def add_pot(self, request, pk=None):
        group = self.get_object()
        pot_id = request.data.get("pot_id")
        try:
            pot = Pot.objects.get(id=pot_id, owner=request.user)
            group.pots.add(pot)
            return Response(
                {"status": "Pot adicionado ao grupo"}, status=status.HTTP_200_OK
            )
        except Pot.DoesNotExist:
            return Response(
                {"error": "Pot não encontrado ou não pertence a você"},
                status=status.HTTP_404_NOT_FOUND,
            )

    @action(detail=True, methods=["post"], url_path="remove-pot")
    def remove_pot(self, request, pk=None):
        group = self.get_object()
        pot_id = request.data.get("pot_id")
        try:
            pot = Pot.objects.get(id=pot_id, owner=request.user)
            group.pots.remove(pot)
            return Response(
                {"status": "Pot removido do grupo"}, status=status.HTTP_200_OK
            )
        except Pot.DoesNotExist:
            return Response(
                {"error": "Pot não encontrado ou não pertence a você"},
                status=status.HTTP_404_NOT_FOUND,
            )


# -----------------------------------------------------------------------------
# Views Específicas (Não-ViewSet)
# -----------------------------------------------------------------------------


# --- VIEW ADICIONADA PARA LISTAR FAVORITOS ---
class FavoritePotsListView(generics.ListAPIView):
    serializer_class = PotSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        customer, created = Customer.objects.get_or_create(user=self.request.user)
        return customer.pots_favoritos.all()


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def user_plant_stats(request):
    plant_count = (
        Pot.objects.filter(owner=request.user).values("plant").distinct().count()
    )
    return Response(
        {
            "username": request.user.username,
            "distinct_plant_count": plant_count,
        }
    )


@api_view(["POST"])
@authentication_classes([APIKeyAuthentication])
@permission_classes([IsAuthenticated])
def receive_sensor_data(request):
    # 1. Busca a API Key no Header (ou no corpo, como fallback)
    api_key = request.headers.get("X-API-Key") or request.data.get("api_key")

    if not api_key:
        return Response(
            {"error": "API Key não fornecida"}, status=status.HTTP_400_BAD_REQUEST
        )

    # 2. Tenta encontrar o Vaso (Seja por ID ou Slug interno, o Django resolve)
    try:
        pot = Pot.objects.get(api_key=api_key)
    except Pot.DoesNotExist:
        return Response(
            {"error": "Chave de API inválida"}, status=status.HTTP_404_NOT_FOUND
        )

    # 3. Pega os dados de leitura
    incoming_readings = request.data.get("readings")
    if not incoming_readings:
        incoming_readings = request.data

    # 4. Passa APENAS os dados de leitura para o Serializer validar
    # (Não passamos o 'pot' aqui no data, pois o serializer não espera mais isso)
    serializer = SensorDataSerializer(data={"readings_json": incoming_readings})

    if serializer.is_valid():
        # 5. AQUI ESTÁ A MÁGICA: Injetamos o objeto 'pot' na hora de salvar
        serializer.save(pot=pot)

        print(f"✅ Dados salvos para o vaso: {pot.name} ({pot.slug})")
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    else:
        print("⚠️ Erro de validação:", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
