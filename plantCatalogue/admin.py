# plantCatalogue/admin.py

from django.contrib import admin

from .models import Plant


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "plant_type",
        "ideal_temperature_min",
        "ideal_temperature_max",
        "ideal_humidity_min",
        "ideal_humidity_max",
        "ideal_soil_moisture_min",
        "ideal_soil_moisture_max",
        "ideal_light_min",
        "ideal_light_max",
        "ideal_PH_min",
        "ideal_PH_max",
    )
    list_filter = ("plant_type",)
    search_fields = ("name",)
