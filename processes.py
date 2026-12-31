import psutil
import time


def get_process_data():

    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "cpu_percent", "memory_percent"]
    ):

        try:

            info = process.info

            processes.append({
                "pid": info["pid"],
                "name": info["name"],
                "cpu": info["cpu_percent"],
                "memory": info["memory_percent"]
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            pass

    return processes


print("======================================")
print("       TOP RESOURCE PROCESSES")
print("======================================")

# Give processes a moment to calculate CPU usage
for process in psutil.process_iter():
    try:
        process.cpu_percent(None)
    except:
        pass

time.sleep(1)

processes = get_process_data()


# Sort by CPU usage
top_cpu = sorted(
    processes,
    key=lambda x: x["cpu"],
    reverse=True
)


print("\nTOP CPU CONSUMING PROCESSES")
print("--------------------------------------")

for process in top_cpu[:10]:

    print(
        f"{process['name'][:25]:25} "
        f"CPU: {process['cpu']:6.1f}% "
        f"RAM: {process['memory']:6.1f}%"
    )


# Sort by RAM usage
top_memory = sorted(
    processes,
    key=lambda x: x["memory"],
    reverse=True
)


print("\nTOP RAM CONSUMING PROCESSES")
print("--------------------------------------")

for process in top_memory[:10]:

    print(
        f"{process['name'][:25]:25} "
        f"CPU: {process['cpu']:6.1f}% "
        f"RAM: {process['memory']:6.1f}%"
    )