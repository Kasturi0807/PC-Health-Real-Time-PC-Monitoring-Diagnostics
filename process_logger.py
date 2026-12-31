import psutil
import csv
import os
import time
from datetime import datetime


CSV_FILE = "process_metrics.csv"


# ----------------------------------------
# Create CSV file if it doesn't exist
# ----------------------------------------

def create_csv():

    if not os.path.exists(CSV_FILE):

        with open(CSV_FILE, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "pid",
                "process_name",
                "cpu_percent",
                "memory_percent"
            ])


# ----------------------------------------
# Prepare CPU measurements
# ----------------------------------------

def prepare_processes():

    for process in psutil.process_iter():

        try:
            process.cpu_percent(None)

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            pass


# ----------------------------------------
# Collect process information
# ----------------------------------------

def collect_processes():

    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "memory_percent"]
    ):

        try:

            cpu = process.cpu_percent(None)

            memory = process.info["memory_percent"]

            processes.append({
                "pid": process.info["pid"],
                "name": process.info["name"],
                "cpu": cpu,
                "memory": memory
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            pass

    return processes


# ----------------------------------------
# Start program
# ----------------------------------------

create_csv()

print("======================================")
print("       PROCESS DATA LOGGER")
print("======================================")

print("Collecting process information...")
print("Press CTRL + C to stop.\n")


try:

    while True:

        # Prepare CPU measurement
        prepare_processes()

        # Wait so CPU usage can be calculated
        time.sleep(1)

        # Collect data
        processes = collect_processes()

        # Sort by CPU usage
        processes.sort(
            key=lambda x: x["cpu"],
            reverse=True
        )

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        # Save top 15 processes
        top_processes = processes[:15]

        with open(
            CSV_FILE,
            "a",
            newline=""
        ) as file:

            writer = csv.writer(file)

            for process in top_processes:

                writer.writerow([
                    timestamp,
                    process["pid"],
                    process["name"],
                    process["cpu"],
                    process["memory"]
                ])

        print("--------------------------------------")
        print("Time:", timestamp)

        print("\nTop CPU processes:")

        for process in top_processes[:5]:

            print(
                f"{process['name'][:25]:25} "
                f"CPU: {process['cpu']:6.1f}% "
                f"RAM: {process['memory']:6.1f}%"
            )

        print()

        # Collect every 5 seconds
        time.sleep(4)


except KeyboardInterrupt:

    print("\nProcess monitoring stopped.")

    print(
        "Data saved in:",
        CSV_FILE
    )