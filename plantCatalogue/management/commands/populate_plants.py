# plantCatalogue/management/commands/populate_plants.py

from django.core.management.base import BaseCommand
from plantCatalogue.models import Plant
import logging

# Configura um logger para este script
logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Popula o banco de dados com um catálogo inicial de plantas e seus parâmetros ideais.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Iniciando o processo de popular o banco de dados com plantas...'))

        # Lista de plantas com seus dados. 
        # Estes valores são médias e podem variar um pouco dependendo da fonte ou variedade da planta.
        plant_data = [
            {
                'name': 'Tomate',
                'ideal_temperature_min': 18.0, 'ideal_temperature_max': 26.0,
                'ideal_humidity_min': 60.0, 'ideal_humidity_max': 80.0,
                'ideal_soil_moisture_min': 60.0, 'ideal_soil_moisture_max': 80.0,
                'ideal_light_min': 20000.0, 'ideal_light_max': 40000.0, # Exposição a sol pleno
                'ideal_PH_min': 6.0, 'ideal_PH_max': 6.8,
            },
            {
                'name': 'Alface',
                'ideal_temperature_min': 15.0, 'ideal_temperature_max': 22.0,
                'ideal_humidity_min': 60.0, 'ideal_humidity_max': 70.0,
                'ideal_soil_moisture_min': 50.0, 'ideal_soil_moisture_max': 70.0,
                'ideal_light_min': 10000.0, 'ideal_light_max': 25000.0, # Gosta de luz, mas tolera alguma sombra
                'ideal_PH_min': 6.0, 'ideal_PH_max': 7.0,
            },
            {
                'name': 'Manjericão',
                'ideal_temperature_min': 20.0, 'ideal_temperature_max': 30.0,
                'ideal_humidity_min': 50.0, 'ideal_humidity_max': 70.0,
                'ideal_soil_moisture_min': 40.0, 'ideal_soil_moisture_max': 60.0, # Solo bem drenado
                'ideal_light_min': 15000.0, 'ideal_light_max': 35000.0, # Precisa de bastante sol
                'ideal_PH_min': 6.0, 'ideal_PH_max': 7.5,
            },
            {
                'name': 'Morango',
                'ideal_temperature_min': 15.0, 'ideal_temperature_max': 25.0,
                'ideal_humidity_min': 60.0, 'ideal_humidity_max': 85.0,
                'ideal_soil_moisture_min': 60.0, 'ideal_soil_moisture_max': 80.0,
                'ideal_light_min': 25000.0, 'ideal_light_max': 45000.0, # Sol pleno para boa frutificação
                'ideal_PH_min': 5.5, 'ideal_PH_max': 6.5,
            },
            {
                'name': 'Pimentão',
                'ideal_temperature_min': 21.0, 'ideal_temperature_max': 29.0,
                'ideal_humidity_min': 65.0, 'ideal_humidity_max': 80.0,
                'ideal_soil_moisture_min': 50.0, 'ideal_soil_moisture_max': 70.0,
                'ideal_light_min': 20000.0, 'ideal_light_max': 40000.0, # Sol pleno
                'ideal_PH_min': 5.5, 'ideal_PH_max': 7.0,
            }
        ]

        for data in plant_data:
            # Usando get_or_create para evitar duplicatas se o script for rodado mais de uma vez.
            # Ele busca uma planta com o `name` especificado. Se encontrar, não faz nada.
            # Se não encontrar, cria uma nova com todos os dados em `defaults`.
            plant, created = Plant.objects.get_or_create(
                name=data['name'],
                defaults={
                    'ideal_temperature_min': data['ideal_temperature_min'],
                    'ideal_temperature_max': data['ideal_temperature_max'],
                    'ideal_humidity_min': data['ideal_humidity_min'],
                    'ideal_humidity_max': data['ideal_humidity_max'],
                    'ideal_soil_moisture_min': data['ideal_soil_moisture_min'],
                    'ideal_soil_moisture_max': data['ideal_soil_moisture_max'],
                    'ideal_light_min': data['ideal_light_min'],
                    'ideal_light_max': data['ideal_light_max'],
                    'ideal_PH_min': data['ideal_PH_min'],
                    'ideal_PH_max': data['ideal_PH_max'],
                }
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f'Planta "{plant.name}" criada com sucesso.'))
            else:
                self.stdout.write(self.style.WARNING(f'Planta "{plant.name}" já existe no banco de dados.'))

        self.stdout.write(self.style.SUCCESS('Processo finalizado.'))