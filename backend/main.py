from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import pandas as pd
import psutil
import os


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="PC Health AI",
    description="PC monitoring and diagnostic system",
    version="1.0"
)


# ============================================================
# CORS - ALLOW REACT FRONTEND
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# FILE PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

SYSTEM_FILE = os.path.join(
    BASE_DIR,
    "system_metrics.csv"
)

PROCESS_FILE = os.path.join(
    BASE_DIR,
    "process_metrics.csv"
)


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():

    return {
        "message": "PC Health AI Backend is running"
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/api/health")
def health():

    return {
        "status": "healthy"
    }


# ============================================================
# CURRENT SYSTEM DATA
# ============================================================

@app.get("/api/system/current")
def current_system():

    cpu = psutil.cpu_percent(interval=0.5)

    ram = psutil.virtual_memory().percent

    disk = psutil.disk_usage("/").percent

    return {
        "cpu": round(cpu, 2),
        "ram": round(ram, 2),
        "disk": round(disk, 2)
    }


# ============================================================
# SYSTEM HISTORY
# ============================================================

@app.get("/api/system/history")
def system_history():

    if not os.path.exists(SYSTEM_FILE):

        return []

    try:

        df = pd.read_csv(SYSTEM_FILE)

        df = df.tail(100)

        df = df.where(
            pd.notnull(df),
            None
        )

        return df.to_dict(
            orient="records"
        )

    except Exception as error:

        return {
            "error": str(error)
        }


# ============================================================
# TOP PROCESSES
# ============================================================

@app.get("/api/processes/top")
def top_processes():

    if not os.path.exists(PROCESS_FILE):

        return []

    try:

        df = pd.read_csv(PROCESS_FILE)

        if df.empty:

            return []

        df["cpu_percent"] = pd.to_numeric(
            df["cpu_percent"],
            errors="coerce"
        )

        df["memory_percent"] = pd.to_numeric(
            df["memory_percent"],
            errors="coerce"
        )

        df = df.dropna(
            subset=[
                "cpu_percent",
                "memory_percent"
            ]
        )

        if df.empty:

            return []

        latest_timestamp = df["timestamp"].iloc[-1]

        latest = df[
            df["timestamp"] == latest_timestamp
        ]

        latest = latest.sort_values(
            by="cpu_percent",
            ascending=False
        )

        latest = latest.head(10)

        result = []

        for _, row in latest.iterrows():

            result.append({

                "pid": int(row["pid"]),

                "process_name": str(
                    row["process_name"]
                ),

                "cpu": round(
                    float(row["cpu_percent"]),
                    2
                ),

                "memory": round(
                    float(row["memory_percent"]),
                    2
                )
            })

        return result

    except Exception as error:

        return {
            "error": str(error)
        }


# ============================================================
# PC DIAGNOSIS
# ============================================================

# ============================================================
# SMART PC DIAGNOSIS
# ============================================================

@app.get("/api/diagnosis")
def diagnosis():

    # --------------------------------------------------------
    # CURRENT SYSTEM USAGE
    # --------------------------------------------------------

    cpu = psutil.cpu_percent(interval=0.5)

    ram = psutil.virtual_memory().percent

    disk = psutil.disk_usage("/").percent


    # --------------------------------------------------------
    # LOAD HISTORICAL DATA
    # --------------------------------------------------------

    problems = []

    recommendations = []

    baseline_cpu = None
    baseline_ram = None


    if os.path.exists(SYSTEM_FILE):

        try:

            df = pd.read_csv(SYSTEM_FILE)

            df = df.dropna(
                subset=[
                    "cpu_percent",
                    "ram_percent",
                    "disk_percent"
                ]
            )

            if not df.empty:

                baseline_cpu = df["cpu_percent"].mean()

                baseline_ram = df["ram_percent"].mean()

        except Exception:

            pass


    # --------------------------------------------------------
    # CPU DIAGNOSIS
    # --------------------------------------------------------

    if baseline_cpu is not None:

        if cpu > baseline_cpu * 2 and cpu > 50:

            problems.append(
                f"CPU usage is unusually high "
                f"({cpu:.1f}%)."
            )

            recommendations.append(
                "Check the Top Processes section "
                "for applications consuming high CPU."
            )

    elif cpu >= 90:

        problems.append(
            f"High CPU usage detected ({cpu:.1f}%)."
        )

        recommendations.append(
            "Check the Top Processes section "
            "for applications consuming high CPU."
        )


    # --------------------------------------------------------
    # RAM DIAGNOSIS
    # --------------------------------------------------------

    if baseline_ram is not None:

        if ram > baseline_ram * 1.15 and ram > 80:

            problems.append(
                f"RAM usage is unusually high "
                f"({ram:.1f}%)."
            )

            recommendations.append(
                "Close unused applications or browser "
                "tabs to reduce memory usage."
            )

    elif ram >= 90:

        problems.append(
            f"High RAM usage detected ({ram:.1f}%)."
        )

        recommendations.append(
            "Close unused applications or browser tabs."
        )


    # --------------------------------------------------------
    # DISK STORAGE
    # --------------------------------------------------------

    if disk >= 90:

        problems.append(
            f"Disk storage is nearly full "
            f"({disk:.1f}% used)."
        )

        recommendations.append(
            "Free up disk space by removing unnecessary "
            "files or applications."
        )


    # --------------------------------------------------------
    # FIND TOP PROCESS
    # --------------------------------------------------------

    top_process = None

    process_data = top_processes()

    if isinstance(process_data, list) and len(process_data) > 0:

        # Ignore Windows idle process

        usable_processes = [
            p for p in process_data
            if p["process_name"].lower()
            != "system idle process"
        ]

        if len(usable_processes) > 0:

            # Find process using most RAM

            top_process = max(
                usable_processes,
                key=lambda p: p["memory"]
            )


    # --------------------------------------------------------
    # BUILD RESPONSE
    # --------------------------------------------------------

    if len(problems) == 0:

        return {
            "status": "healthy",

            "message":
                "No significant performance problems detected.",

            "problems": [],

            "recommendations": [],

            "top_process": top_process,

            "current": {
                "cpu": round(cpu, 2),
                "ram": round(ram, 2),
                "disk": round(disk, 2)
            },

            "baseline": {
                "cpu":
                    round(baseline_cpu, 2)
                    if baseline_cpu is not None
                    else None,

                "ram":
                    round(baseline_ram, 2)
                    if baseline_ram is not None
                    else None
            }
        }


    return {

        "status": "warning",

        "message":
            "Potential performance problems detected.",

        "problems": problems,

        "recommendations": recommendations,

        "top_process": top_process,

        "current": {
            "cpu": round(cpu, 2),
            "ram": round(ram, 2),
            "disk": round(disk, 2)
        },

        "baseline": {
            "cpu":
                round(baseline_cpu, 2)
                if baseline_cpu is not None
                else None,

            "ram":
                round(baseline_ram, 2)
                if baseline_ram is not None
                else None
        }
    }

    # --------------------------------------------------------
    # GET CURRENT CPU / RAM / DISK
    # --------------------------------------------------------

    cpu = psutil.cpu_percent(
        interval=0.5
    )

    ram = psutil.virtual_memory().percent

    disk = psutil.disk_usage("/").percent


    problems = []


    # --------------------------------------------------------
    # CPU DIAGNOSIS
    # --------------------------------------------------------

    if cpu >= 90:

        processes = top_processes()

        if (
            isinstance(processes, list)
            and len(processes) > 0
        ):

            top_cpu_process = processes[0]

            problems.append(
                f"High CPU usage detected ({cpu:.1f}%). "
                f"{top_cpu_process['process_name']} "
                f"is using "
                f"{top_cpu_process['cpu']:.1f}% CPU."
            )

        else:

            problems.append(
                f"High CPU usage detected ({cpu:.1f}%)."
            )


    # --------------------------------------------------------
    # RAM DIAGNOSIS
    # --------------------------------------------------------

    if ram >= 90:

        processes = top_processes()

        if (
            isinstance(processes, list)
            and len(processes) > 0
        ):

            top_ram_process = max(
                processes,
                key=lambda process: process["memory"]
            )

            problems.append(
                f"High RAM usage detected ({ram:.1f}%). "
                f"{top_ram_process['process_name']} "
                f"is using "
                f"{top_ram_process['memory']:.1f}% memory."
            )

        else:

            problems.append(
                f"High RAM usage detected ({ram:.1f}%)."
            )


    # --------------------------------------------------------
    # DISK DIAGNOSIS
    # --------------------------------------------------------

    if disk >= 90:

        problems.append(
            f"Low available storage detected. "
            f"{disk:.1f}% of disk capacity is used."
        )


    # --------------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------------

    if len(problems) == 0:

        return {
            "status": "healthy",
            "message": "No major performance problems detected.",
            "problems": []
        }


    return {
        "status": "warning",
        "message": "Potential performance problems detected.",
        "problems": problems
    }


# ============================================================
# PROJECT INFORMATION
# ============================================================

@app.get("/api/info")
def project_info():

    return {
        "project": "PC Health AI",
        "backend": "FastAPI",
        "monitoring": "psutil",
        "frontend": "React",
        "storage": "CSV"
    }