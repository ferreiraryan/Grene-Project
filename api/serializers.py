# customer/serializers.py
from rest_framework import serializers
from customer.models import Customer, Pot, Plant, PotGroup, SensorData
import json


class PlantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plant
        fields = ["id", "name"]


class PlantDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plant
        fields = [
            "name",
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
        ]


class PotSerializer(serializers.ModelSerializer):
    plant_name = serializers.CharField(source="plant.name", read_only=True)
    owner_username = serializers.CharField(source="owner.username", read_only=True)

    plant = serializers.PrimaryKeyRelatedField(
        queryset=Plant.objects.all(), write_only=True
    )

    class Meta:
        model = Pot
        fields = ["id", "name", "slug", "plant", "plant_name", "owner_username"]
        read_only_fields = ["id", "slug", "owner_username"]

    def create(self, validated_data):
        owner = self.context["request"].user
        validated_data["owner"] = owner
        return super().create(validated_data)


class PotGroupSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")
    # Usamos o PotSerializer para mostrar os detalhes dos pots, não apenas seus IDs
    pots = PotSerializer(many=True, read_only=True)

    class Meta:
        model = PotGroup
        fields = ["id", "name", "description", "owner", "pots"]


# ATUALIZE: O serializer do Customer para incluir os pots favoritos
class CustomerSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")
    # Usamos o PotSerializer aqui também
    pots_favoritos = PotSerializer(many=True, read_only=True)

    class Meta:
        model = Customer
        # Inclua 'pots_favoritos' nos seus campos
        fields = ["id", "user", "pots_favoritos"]


class SensorDataAppSerializer(serializers.ModelSerializer):
    pot_name = serializers.CharField(source="pot.name", read_only=True)
    plant_name = serializers.CharField(source="pot.plant.name", read_only=True)

    # O campo readings_json será retornado como uma string JSON
    # Se você quiser que ele retorne como um objeto Python, adicione um SerializerMethodField
    # readings = serializers.SerializerMethodField()
    # def get_readings(self, obj):
    #     return obj.readings # Usa o @property do modelo

    class Meta:
        model = SensorData
        fields = [
            "id",
            "pot",
            "pot_name",
            "plant_name",
            "readings_json",
            "timestamp",
        ]  # Use readings_json
        read_only_fields = [
            "id",
            "pot",
            "pot_name",
            "plant_name",
            "readings_json",
            "timestamp",
        ]


class SensorDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorData
        # O serializer só valida o JSON das leituras.
        # O vínculo com o Vaso será feito na View.
        fields = ["readings_json"]
