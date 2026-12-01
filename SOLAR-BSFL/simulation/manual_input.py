
def validate_inputs(temp, moisture, solar_voltage, battery):

    errors = []

    if not 15 <= temp <= 55:
        errors.append(
            "Temperature must be between 15 and 55 °C."
        )

    if not 0 <= moisture <= 100:
        errors.append(
            "Moisture must be between 0 and 100%."
        )

    if not 0 <= solar_voltage <= 100:
        errors.append(
            "Solar voltage must be between 0 and 100 V."
        )

    if not 0 <= battery <= 100:
        errors.append(
            "Battery must be between 0 and 100%."
        )

    return errors
