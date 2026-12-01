
import csv
import os
from datetime import datetime

CSV_FILE = "data/simulation_history.csv"


def save_simulation(result, solar_voltage, battery):

    os.makedirs("data", exist_ok=True)

    file_exists = os.path.isfile(CSV_FILE)

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Timestamp",
                "Temperature",
                "Moisture",
                "Solar Voltage",
                "Battery",
                "Ventilation Output",
                "Ventilation Action",
                "Moisture Action"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            result["temperature"],
            result["moisture"],
            solar_voltage,
            battery,
            round(result["ventilation"], 2),
            result["ventilation_action"],
            result["moisture_action"]
        ])


def get_history():

    if not os.path.exists(CSV_FILE):
        return []

    records = []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:
            records.append(row)

    return records


def clear_history():

    if os.path.exists(CSV_FILE):
        os.remove(CSV_FILE)
