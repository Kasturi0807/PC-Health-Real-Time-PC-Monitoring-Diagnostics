import pandas as pd
import matplotlib.pyplot as plt


# Read the CSV file
data = pd.read_csv("system_metrics.csv")


# Convert timestamp into proper date/time format
data["timestamp"] = pd.to_datetime(data["timestamp"])


# -------------------------------
# CPU GRAPH
# -------------------------------

plt.figure(figsize=(10, 5))

plt.plot(
    data["timestamp"],
    data["cpu_percent"]
)

plt.title("CPU Usage Over Time")
plt.xlabel("Time")
plt.ylabel("CPU Usage (%)")

plt.xticks(rotation=45)

plt.tight_layout()

plt.show()


# -------------------------------
# RAM GRAPH
# -------------------------------

plt.figure(figsize=(10, 5))

plt.plot(
    data["timestamp"],
    data["ram_percent"]
)

plt.title("RAM Usage Over Time")
plt.xlabel("Time")
plt.ylabel("RAM Usage (%)")

plt.xticks(rotation=45)

plt.tight_layout()

plt.show()


# -------------------------------
# DISK STORAGE GRAPH
# -------------------------------

plt.figure(figsize=(10, 5))

plt.plot(
    data["timestamp"],
    data["disk_percent"]
)

plt.title("Disk Usage Over Time")
plt.xlabel("Time")
plt.ylabel("Disk Usage (%)")

plt.xticks(rotation=45)

plt.tight_layout()

plt.show()