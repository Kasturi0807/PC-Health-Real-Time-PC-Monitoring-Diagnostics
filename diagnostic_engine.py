import pandas as pd


# ============================================================
# LOAD FILES
# ============================================================

system = pd.read_csv("system_metrics.csv")

processes = pd.read_csv("process_metrics.csv")


# ============================================================
# CLEAN SYSTEM DATA
# ============================================================

system = system.dropna(
    subset=[
        "cpu_percent",
        "ram_percent",
        "disk_percent"
    ]
)


# ============================================================
# CLEAN PROCESS DATA
# ============================================================

processes["cpu_percent"] = pd.to_numeric(
    processes["cpu_percent"],
    errors="coerce"
)

processes["memory_percent"] = pd.to_numeric(
    processes["memory_percent"],
    errors="coerce"
)

processes = processes.dropna(
    subset=[
        "cpu_percent",
        "memory_percent"
    ]
)


# ============================================================
# BASELINE
# ============================================================

cpu_mean = system["cpu_percent"].mean()
cpu_std = system["cpu_percent"].std()

ram_mean = system["ram_percent"].mean()
ram_std = system["ram_percent"].std()

disk_mean = system["disk_percent"].mean()
disk_std = system["disk_percent"].std()


cpu_limit = cpu_mean + (2 * cpu_std)
ram_limit = ram_mean + (2 * ram_std)
disk_limit = disk_mean + (2 * disk_std)


# ============================================================
# CURRENT SYSTEM STATE
# ============================================================

current = system.iloc[-1]

current_cpu = current["cpu_percent"]
current_ram = current["ram_percent"]
current_disk = current["disk_percent"]


# ============================================================
# FIND LATEST PROCESS DATA
# ============================================================

latest_timestamp = processes["timestamp"].iloc[-1]

latest_processes = processes[
    processes["timestamp"] == latest_timestamp
].copy()


# Remove Windows idle process because it can distort CPU results

latest_processes = latest_processes[
    latest_processes["process_name"]
    .str.lower()
    != "system idle process"
]


# ============================================================
# DIAGNOSIS
# ============================================================

diagnoses = []


# ------------------------------------------------------------
# CPU
# ------------------------------------------------------------

if current_cpu > cpu_limit:

    if not latest_processes.empty:

        top_cpu = latest_processes.sort_values(
            by="cpu_percent",
            ascending=False
        ).iloc[0]

        diagnoses.append(
            f"CPU usage is unusually high "
            f"({current_cpu:.1f}%). "
            f"Likely contributor: "
            f"{top_cpu['process_name']} "
            f"using {top_cpu['cpu_percent']:.1f}% CPU."
        )

    else:

        diagnoses.append(
            f"CPU usage is unusually high "
            f"({current_cpu:.1f}%)."
        )


# ------------------------------------------------------------
# RAM
# ------------------------------------------------------------

if current_ram > ram_limit:

    if not latest_processes.empty:

        top_ram = latest_processes.sort_values(
            by="memory_percent",
            ascending=False
        ).iloc[0]

        diagnoses.append(
            f"RAM usage is unusually high "
            f"({current_ram:.1f}%). "
            f"Likely contributor: "
            f"{top_ram['process_name']} "
            f"using {top_ram['memory_percent']:.1f}% memory."
        )

    else:

        diagnoses.append(
            f"RAM usage is unusually high "
            f"({current_ram:.1f}%)."
        )


# ------------------------------------------------------------
# DISK
# ------------------------------------------------------------

if current_disk > disk_limit:

    diagnoses.append(
        f"Disk usage is unusually high "
        f"({current_disk:.1f}%)."
    )


# ============================================================
# DISPLAY
# ============================================================

print()
print("================================================")
print("             PC HEALTH AI")
print("          DIAGNOSTIC ENGINE")
print("================================================")

print()

print(f"CPU : {current_cpu:.1f}%")
print(f"RAM : {current_ram:.1f}%")
print(f"Disk: {current_disk:.1f}%")

print()
print("------------------------------------------------")

if len(diagnoses) == 0:

    print("STATUS: NORMAL")
    print()
    print("No significant abnormal behavior detected.")

else:

    print("STATUS: ANOMALY DETECTED")
    print()

    for diagnosis in diagnoses:

        print("⚠", diagnosis)


print()
print("================================================")