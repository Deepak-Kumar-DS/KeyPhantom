"""
KeyPhantom System Monitor

Monitors local system resources:
- CPU Usage
- RAM Usage
- Disk Usage
- Running Processes
- System Information
"""

import platform
import psutil
from datetime import datetime


class SystemMonitor:

    def __init__(self):

        self.boot_time = psutil.boot_time()

    # =====================================
    # CPU INFORMATION
    # =====================================

    def get_cpu_info(self):

        return {
            "processor": platform.processor(),
            "cores_physical": psutil.cpu_count(
                logical=False
            ),
            "cores_logical": psutil.cpu_count(
                logical=True
            ),
            "usage_percent": psutil.cpu_percent(
                interval=1
            ),
            "frequency": self.get_cpu_frequency(),
        }

    def get_cpu_frequency(self):

        frequency = psutil.cpu_freq()

        if frequency is None:
            return None

        return {
            "current_mhz": round(
                frequency.current, 2
            ),
            "min_mhz": round(
                frequency.min, 2
            ),
            "max_mhz": round(
                frequency.max, 2
            ),
        }

    # =====================================
    # RAM INFORMATION
    # =====================================

    def get_memory_info(self):

        memory = psutil.virtual_memory()

        return {
            "total_gb": round(
                memory.total / (1024 ** 3), 2
            ),
            "available_gb": round(
                memory.available / (1024 ** 3), 2
            ),
            "used_gb": round(
                memory.used / (1024 ** 3), 2
            ),
            "usage_percent": memory.percent,
        }

    # =====================================
    # DISK INFORMATION
    # =====================================

    def get_disk_info(self):

        partitions = []

        for partition in psutil.disk_partitions():

            try:

                usage = psutil.disk_usage(
                    partition.mountpoint
                )

                partitions.append({

                    "device": partition.device,

                    "mountpoint": partition.mountpoint,

                    "filesystem": partition.fstype,

                    "total_gb": round(
                        usage.total / (1024 ** 3), 2
                    ),

                    "used_gb": round(
                        usage.used / (1024 ** 3), 2
                    ),

                    "free_gb": round(
                        usage.free / (1024 ** 3), 2
                    ),

                    "usage_percent": usage.percent,

                })

            except (PermissionError, OSError):

                continue

        return partitions

    # =====================================
    # RUNNING PROCESSES
    # =====================================

    def get_running_processes(self, limit=20):

        processes = []

        for process in psutil.process_iter(
            [
                "pid",
                "name",
                "username",
                "memory_percent",
                "cpu_percent",
                "status",
            ]
        ):

            try:

                info = process.info

                processes.append({

                    "pid": info["pid"],

                    "name": info["name"],

                    "username": info["username"],

                    "memory_percent": round(
                        info["memory_percent"] or 0, 2
                    ),

                    "cpu_percent": round(
                        info["cpu_percent"] or 0, 2
                    ),

                    "status": info["status"],

                })

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess
            ):

                continue

        processes.sort(
            key=lambda item: item["memory_percent"],
            reverse=True
        )

        return processes[:limit]

    # =====================================
    # SYSTEM INFORMATION
    # =====================================

    def get_system_info(self):

        uptime_seconds = (
            datetime.now().timestamp() - self.boot_time
        )

        uptime_hours = uptime_seconds / 3600

        return {

            "system": platform.system(),

            "release": platform.release(),

            "version": platform.version(),

            "machine": platform.machine(),

            "processor": platform.processor(),

            "hostname": platform.node(),

            "uptime_hours": round(
                uptime_hours, 2
            ),

            "boot_time": datetime.fromtimestamp(
                self.boot_time
            ).strftime("%Y-%m-%d %H:%M:%S"),

        }

    # =====================================
    # COMPLETE SYSTEM REPORT
    # =====================================

    def get_system_report(self):

        return {

            "system": self.get_system_info(),

            "cpu": self.get_cpu_info(),

            "memory": self.get_memory_info(),

            "disk": self.get_disk_info(),

            "processes": self.get_running_processes(),

        }