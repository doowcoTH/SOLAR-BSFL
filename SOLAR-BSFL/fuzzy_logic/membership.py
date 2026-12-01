
def triangular(x, a, b, c):
    """Triangular membership function."""

    if x <= a or x >= c:
        return 0.0

    if x == b:
        return 1.0

    if x < b:
        return (x - a) / (b - a)

    return (c - x) / (c - b)


def temperature_membership(temp):
    return {
        "low": triangular(temp, 15, 25, 32),
        "optimal": triangular(temp, 28, 35, 42),
        "high": triangular(temp, 38, 45, 55)
    }


def moisture_membership(moisture):
    return {
        "dry": triangular(moisture, 0, 25, 45),
        "optimal": triangular(moisture, 35, 55, 75),
        "wet": triangular(moisture, 65, 85, 100)
    }


def get_membership_results(temp, moisture):

    temperature = temperature_membership(temp)
    moisture_values = moisture_membership(moisture)

    return {
        "temperature": temperature,
        "moisture": moisture_values
    }
