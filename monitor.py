import psutil
import time
import csv
import os
from datetime import datetime


CSV_FILE = "system_metrics.csv"


def create_csv():

    if not os.path.exists(CSV_FILE):

        with open(CSV_FILE, "w", newline="") as file:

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


def collect_data():

    cpu = psutil.cpu_percent(interval=1)

    ram = psutil.virtual_memory().percent

    disk = psutil.disk_usage('/').percent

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


create_csv()

print("===================================")
print("       PC HEALTH MONITOR")
print("===================================")
print("Data collection started.")
print("Press CTRL + C to stop.\n")


try:

    while True:

        data = collect_data()

        with open(CSV_FILE, "a", newline="") as file:

            writer = csv.writer(file)

            writer.writerow(data)

        print("-----------------------------------")

        print("Time:", data[0])

        print("CPU Usage:", data[1], "%")

        print("RAM Usage:", data[2], "%")

        print("Disk Usage:", data[3], "%")

        print("Network Sent:", data[4], "bytes")

        print("Network Received:", data[5], "bytes")

        print("Disk Read:", data[6], "bytes")

        print("Disk Write:", data[7], "bytes")

        time.sleep(2)


except KeyboardInterrupt:

    print("\nMonitoring stopped.")
    print("Data saved in:", CSV_FILE)