# api/urls.py

from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

# Importa o módulo de views inteiro para manter a consistência
from . import views

# O namespace 'api' é definido no include em Grene/urls.py
app_name = "api"

# 1. Cria um roteador para os ViewSets, que gerencia as URLs de CRUD automaticamente
router = DefaultRouter()
# CORREÇÃO: Usa o prefixo 'views.' para registrar os ViewSets
router.register(r"pots", views.PotViewSet, basename="pot")
router.register(r"plants", views.PlantViewSet, basename="plant")
router.register(r"pot-groups", views.PotGroupViewSet, basename="potgroup")


# 2. Define as URL Patterns completas
urlpatterns = [
    # Rotas de Autenticação (mantendo o caminho que você já usava)
    path("autenticar/", TokenObtainPairView.as_view(), name="autenticar_token"),
    path("autenticar/refresh/", TokenRefreshView.as_view(), name="refresh_token"),
    # Rotas geradas automaticamente pelo Router para Pots, Plants e PotGroups
    path("", include(router.urls)),
    # Rotas para views específicas que não são parte de um ViewSet padrão
    # CORREÇÃO: Usa o prefixo 'views.' para chamar as views
    path("favorite-pots/", views.FavoritePotsListView.as_view(), name="favorite-pots-list"),
    path("stats/", views.user_plant_stats, name="user-plant-stats"),
    path("receive-data/", views.receive_sensor_data, name="receive-sensor-data"),
]
