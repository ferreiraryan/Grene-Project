# plantCatalogue/models.py

from django.db import models


class Plant(models.Model):

    PLANT_TYPES = [
        ("HERB", "Ervas e hortaliças pequenas 🌱"),
        ("GRASS", "Gramíneas e plantas alongadas 🌾"),
        ("FLOWER", "Plantas floríferas ornamentais 🌸"),
        ("SUCCULENT", "Suculentas e cactos 🌵"),
        ("BUSH", "Arbustos e folhagens médias 🌿"),
        ("TREE", "Árvores e frutíferas 🌳"),
    ]
    name = models.CharField(
        max_length=100,
        verbose_name="Nome da Planta",
        help_text="Nome comum da planta (ex: Tomate)",
    )
    plant_type = models.CharField(max_length=15, choices=PLANT_TYPES, default="HERB")
    # Temperatura (mínima e máxima)
    ideal_temperature_min = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Temperatura Mínima Ideal (°C)",
        help_text="Temperatura mínima ideal para cultivo em graus Celsius",
    )
    ideal_temperature_max = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Temperatura Máxima Ideal (°C)",
        help_text="Temperatura máxima ideal para cultivo em graus Celsius",
    )

    # Umidade do ar (mínima e máxima)
    ideal_humidity_min = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Umidade do Ar Mínima Ideal (%)",
        help_text="Umidade relativa do ar mínima ideal",
    )
    ideal_humidity_max = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Umidade do Ar Máxima Ideal (%)",
        help_text="Umidade relativa do ar máxima ideal",
    )

    # Umidade do solo (mínima e máxima)
    ideal_soil_moisture_min = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Umidade do Solo Mínima Ideal (%)",
        help_text="Umidade mínima ideal do solo em porcentagem",
    )
    ideal_soil_moisture_max = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Umidade do Solo Máxima Ideal (%)",
        help_text="Umidade máxima ideal do solo em porcentagem",
    )

    # Luminosidade (mínima e máxima)
    ideal_light_min = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Luminosidade Mínima Ideal (lux)",
        help_text="Intensidade luminosa mínima ideal em lux",
    )
    ideal_light_max = models.FloatField(
        null=True,
        blank=True,
        verbose_name="Luminosidade Máxima Ideal (lux)",
        help_text="Intensidade luminosa máxima ideal em lux",
    )

    # pH do solo (mínima e máxima)
    ideal_PH_min = models.FloatField(
        null=True,
        blank=True,
        verbose_name="pH Mínimo Ideal",
        help_text="Valor mínimo ideal de pH do solo",
    )
    ideal_PH_max = models.FloatField(
        null=True,
        blank=True,
        verbose_name="pH Máximo Ideal",
        help_text="Valor máximo ideal de pH do solo",
    )

    class Meta:
        verbose_name = "Planta"
        verbose_name_plural = "Plantas"
        ordering = ["name"]

    def __str__(self):
        return self.name

