from datetime import timedelta
from django.utils import timezone

from customer.models import Pot, SensorData, Task  # ajusta conforme onde está o Task


def generate_auto_tasks(user):
    """
    Gera/atualiza tarefas automáticas para todos os vasos do usuário.
    """
    window_start = timezone.now() - timedelta(hours=12)

    pots = Pot.objects.filter(owner=user)

    # Exemplo simples: solo seco => cria tarefa de rega
    for pot in pots:
        last_read = (
            SensorData.objects.filter(pot=pot, timestamp__gte=window_start)
            .order_by("-timestamp")
            .first()
        )

        if not last_read:
            continue

        soil = last_read.readings_json.get("soil_moisture")
        light = last_read.readings_json.get("light")

        # Exemplo 1: regar se solo < 30%
        if soil is not None and soil < 30:
            Task.objects.get_or_create(
                pot=pot,
                title=f"Regar {pot.name}",
                auto_generated=True,
                defaults={
                    "description": "Umidade do solo abaixo de 30% nas últimas horas.",
                },
            )

        # Exemplo 2: revisar posição se luz baixa
        if light is not None and light < pot.plant.ideal_light_min:
            Task.objects.get_or_create(
                pot=pot,
                title=f"Ajustar luz de {pot.name}",
                auto_generated=True,
                defaults={
                    "description": "Luz abaixo do ideal na maior parte das últimas horas.",
                },
            )
