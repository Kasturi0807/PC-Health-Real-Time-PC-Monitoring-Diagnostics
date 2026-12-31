import pandas as pd


# ============================================================
# LOAD SYSTEM DATA
# ============================================================

system = pd.read_csv("system_metrics.csv")


# ============================================================
# REMOVE INVALID VALUES
# ============================================================

system = system.dropna(
    subset=["cpu_percent", "ram_percent", "disk_percent"]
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
# DISPLAY RESULTS
# ============================================================

print()
print("========================================")
print("       PC HEALTH AI - BASELINE")
print("========================================")

print()

print("CPU")
print("----------------------------------------")
print(f"Average CPU usage : {cpu_mean:.2f}%")
print(f"Typical variation: {cpu_std:.2f}%")

print()

print("RAM")
print("----------------------------------------")
print(f"Average RAM usage : {ram_mean:.2f}%")
print(f"Typical variation: {ram_std:.2f}%")

print()

print("DISK")
print("----------------------------------------")
print(f"Average disk usage: {disk_mean:.2f}%")
print(f"Typical variation: {disk_std:.2f}%")

print()

print("========================================")
print("Baseline calculation complete.")
print("========================================")