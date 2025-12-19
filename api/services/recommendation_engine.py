def generate_recommendations(sensor_data, plant_data):
    recommendations = []

    # Temperatura
    if sensor_data["temperature"] < plant_data["ideal_temperature_min"]:
        recommendations.append(
            "Aumentar a temperatura ambiente (ex: mova para um local mais quente)."
        )
    elif sensor_data["temperature"] > plant_data["ideal_temperature_max"]:
        recommendations.append(
            "Diminuir a temperatura ambiente (ex: colocar na sombra ou ventilar mais)."
        )

    # Umidade do ar
    if sensor_data["humidity"] < plant_data["ideal_humidity_min"]:
        recommendations.append("Aumentar a umidade do ar (ex: borrifar água ao redor).")
    elif sensor_data["humidity"] > plant_data["ideal_humidity_max"]:
        recommendations.append("Diminuir a umidade do ar (evitar molhar o ambiente).")

    # Umidade do solo
    if sensor_data["soil_moisture"] < plant_data["ideal_soil_moisture_min"]:
        recommendations.append("Regar a planta imediatamente.")
    elif sensor_data["soil_moisture"] > plant_data["ideal_soil_moisture_max"]:
        recommendations.append("Reduzir a rega da planta.")

    # Luz
    if sensor_data["light"] < plant_data["ideal_light_min"]:
        recommendations.append("Mover a planta para um local mais iluminado.")
    elif sensor_data["light"] > plant_data["ideal_light_max"]:
        recommendations.append("Reduzir exposição à luz intensa.")

    return recommendations
