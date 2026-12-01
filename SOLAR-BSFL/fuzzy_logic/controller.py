
from fuzzy_logic.membership import get_membership_results
from fuzzy_logic.rules import evaluate_rules


def fuzzy_controller(temp, moisture):

    membership = get_membership_results(temp, moisture)

    T = membership["temperature"]
    M = membership["moisture"]

    rules = evaluate_rules(T, M)

    numerator = sum(
        rule["activation"] * rule["output"]
        for rule in rules
    )

    denominator = sum(
        rule["activation"]
        for rule in rules
    )

    if denominator == 0:
        ventilation = 15.0
    else:
        ventilation = numerator / denominator

    # Ventilation recommendation
    if ventilation >= 70:
        ventilation_action = "HIGH VENTILATION"

    elif ventilation >= 35:
        ventilation_action = "MODERATE VENTILATION"

    else:
        ventilation_action = "LOW VENTILATION"

    # Moisture recommendation
    if moisture < 35:
        moisture_action = "MOISTURE ADJUSTMENT NEEDED"
        moisture_detail = (
            "Substrate may be too dry. "
            "Evaluate moisture correction."
        )

    elif moisture > 75:
        moisture_action = "REDUCE EXCESS MOISTURE"
        moisture_detail = (
            "Substrate may be too wet. "
            "Evaluate excess moisture management."
        )

    else:
        moisture_action = "MOISTURE ACCEPTABLE"
        moisture_detail = (
            "Continue monitoring substrate moisture."
        )

    return {
        "temperature": temp,
        "moisture": moisture,
        "ventilation": ventilation,
        "ventilation_action": ventilation_action,
        "moisture_action": moisture_action,
        "moisture_detail": moisture_detail,
        "membership": membership,
        "rules": rules
    }
