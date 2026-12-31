import psutil
import csv
import os
import time
from datetime import datetime


SYSTEM_CSV = "system_metrics.csv"
PROCESS_CSV = "process_metrics.csv"


# ==================================================
# SYSTEM CSV
# ==================================================

def create_system_csv():

    if not os.path.exists(SYSTEM_CSV):

        with open(SYSTEM_CSV, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "cpu_percent",
                "ram_percent",
                "disk_percent",
                "bytes_sent",
                "bytes_received",
                "disk_read_bytes",
                "disk_write_bytes"
            ])


# ==================================================
# PROCESS CSV
# ==================================================

def create_process_csv():

    if not os.path.exists(PROCESS_CSV):

        with open(PROCESS_CSV, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "pid",
                "process_name",
                "cpu_percent",
                "memory_percent"
            ])


# ==================================================
# COLLECT SYSTEM DATA
# ==================================================

def collect_system_data():

    cpu = psutil.cpu_percent(interval=1)

    ram = psutil.virtual_memory().percent

    disk = psutil.disk_usage("/").percent

    network = psutil.net_io_counters()

    disk_io = psutil.disk_io_counters()

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    return [
        timestamp,
        cpu,
        ram,
        disk,
        network.bytes_sent,
        network.bytes_recv,
        disk_io.read_bytes,
        disk_io.write_bytes
    ]


# ==================================================
# PREPARE PROCESS CPU MEASUREMENTS
# ==================================================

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


# ==================================================
# COLLECT PROCESS DATA
# ==================================================

def collect_process_data():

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

    processes.sort(
        key=lambda x: x["cpu"],
        reverse=True
    )

    return processes[:15]


# ==================================================
# SAVE SYSTEM DATA
# ==================================================

def save_system_data(data):

    with open(
        SYSTEM_CSV,
        "a",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow(data)


# ==================================================
# SAVE PROCESS DATA
# ==================================================

def save_process_data(
    timestamp,
    processes
):

    with open(
        PROCESS_CSV,
        "a",
        newline=""
    ) as file:

        writer = csv.writer(file)

        for process in processes:

            writer.writerow([
                timestamp,
                process["pid"],
                process["name"],
                process["cpu"],
                process["memory"]
            ])


# ==================================================
# START AGENT
# ==================================================

create_system_csv()

create_process_csv()


print("==========================================")
print("          PC HEALTH AI AGENT")
print("==========================================")
print("Monitoring system and processes...")
print("Press CTRL + C to stop.\n")


try:

    while True:

        # Prepare process measurements
        prepare_processes()

        # Collect system information
        system_data = collect_system_data()

        # Collect process information
        processes = collect_process_data()

        # Save system information
        save_system_data(system_data)

        # Save process information
        save_process_data(
            system_data[0],
            processes
        )

        # Display information
        print("------------------------------------------")

        print(
            "Time:",
            system_data[0]
        )

        print(
            f"CPU: {system_data[1]}%"
        )

        print(
            f"RAM: {system_data[2]}%"
        )

        print(
            f"Disk: {system_data[3]}%"
        )

        print("\nTop processes:")

        for process in processes[:5]:

            print(
                f"  {process['name'][:25]:25} "
                f"CPU: {process['cpu']:5.1f}% "
                f"RAM: {process['memory']:5.1f}%"
            )

        print()

        time.sleep(4)


except KeyboardInterrupt:

    print("\n==========================================")
    print("       PC HEALTH AI AGENT STOPPED")
    print("==========================================")