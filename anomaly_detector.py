import pandas as pd


# ============================================================
# LOAD DATA
# ============================================================

system = pd.read_csv("system_metrics.csv")


# ============================================================
# REMOVE INVALID DATA
# ============================================================

system = system.dropna(
    subset=[
        "cpu_percent",
        "ram_percent",
        "disk_percent"
    ]
)


# ============================================================
# CALCULATE BASELINE
# ============================================================

cpu_mean = system["cpu_percent"].mean()
cpu_std = system["cpu_percent"].std()

ram_mean = system["ram_percent"].mean()
ram_std = system["ram_percent"].std()

disk_mean = system["disk_percent"].mean()
disk_std = system["disk_percent"].std()


# ============================================================
# CURRENT PC STATE
# ============================================================

current = system.iloc[-1]

current_cpu = current["cpu_percent"]
current_ram = current["ram_percent"]
current_disk = current["disk_percent"]


# ============================================================
# ANOMALY THRESHOLDS
# ============================================================

# We consider a value unusual if it is more than
# 2 standard deviations above the normal average.

cpu_limit = cpu_mean + (2 * cpu_std)
ram_limit = ram_mean + (2 * ram_std)
disk_limit = disk_mean + (2 * disk_std)


# ============================================================
# DETECT ANOMALIES
# ============================================================

anomalies = []


if current_cpu > cpu_limit:

    anomalies.append(
        f"CPU usage is unusually high "
        f"({current_cpu:.2f}%)."
    )


if current_ram > ram_limit:

    anomalies.append(
        f"RAM usage is unusually high "
        f"({current_ram:.2f}%)."
    )


if current_disk > disk_limit:

    anomalies.append(
        f"Disk usage is unusually high "
        f"({current_disk:.2f}%)."
    )


# ============================================================
# DISPLAY RESULTS
# ============================================================

print()
print("========================================")
print("       PC HEALTH AI")
print("       ANOMALY DETECTION")
print("========================================")

print()

print(f"Current CPU  : {current_cpu:.2f}%")
print(f"CPU limit    : {cpu_limit:.2f}%")

print()

print(f"Current RAM  : {current_ram:.2f}%")
print(f"RAM limit    : {ram_limit:.2f}%")

print()

print(f"Current Disk : {current_disk:.2f}%")
print(f"Disk limit   : {disk_limit:.2f}%")

print()
print("----------------------------------------")


if len(anomalies) == 0:

    print("STATUS: NORMAL")
    print()
    print("No unusual system behavior detected.")

else:

    print("STATUS: ANOMALY DETECTED")
    print()

    for anomaly in anomalies:

        print("⚠", anomaly)


print()
print("========================================")