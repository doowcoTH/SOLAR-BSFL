
from config import (
    VENTILATION_LOW,
    VENTILATION_MEDIUM,
    VENTILATION_HIGH
)


def evaluate_rules(T, M):

    rules = [
        {
            "name": "R1",
            "condition": "Low Temperature AND Dry",
            "activation": min(T["low"], M["dry"]),
            "output": VENTILATION_LOW
        },
        {
            "name": "R2",
            "condition": "Low Temperature AND Optimal",
            "activation": min(T["low"], M["optimal"]),
            "output": VENTILATION_LOW
        },
        {
            "name": "R3",
            "condition": "Low Temperature AND Wet",
            "activation": min(T["low"], M["wet"]),
            "output": VENTILATION_LOW
        },
        {
            "name": "R4",
            "condition": "Optimal Temperature AND Dry",
            "activation": min(T["optimal"], M["dry"]),
            "output": VENTILATION_LOW
        },
        {
            "name": "R5",
            "condition": "Optimal Temperature AND Optimal",
            "activation": min(T["optimal"], M["optimal"]),
            "output": VENTILATION_LOW
        },
        {
            "name": "R6",
            "condition": "Optimal Temperature AND Wet",
            "activation": min(T["optimal"], M["wet"]),
            "output": VENTILATION_MEDIUM
        },
        {
            "name": "R7",
            "condition": "High Temperature AND Dry",
            "activation": min(T["high"], M["dry"]),
            "output": VENTILATION_MEDIUM
        },
        {
            "name": "R8",
            "condition": "High Temperature AND Optimal",
            "activation": min(T["high"], M["optimal"]),
            "output": VENTILATION_HIGH
        },
        {
            "name": "R9",
            "condition": "High Temperature AND Wet",
            "activation": min(T["high"], M["wet"]),
            "output": VENTILATION_HIGH
        }
    ]

    return rules
    