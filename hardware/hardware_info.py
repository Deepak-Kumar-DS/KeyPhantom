"""
KeyPhantom Hardware Detection Engine

Detects:
- CPU Information
- CPU Cores and Frequency
- GPU Information
- GPU Memory
- RAM Information
- Motherboard Information
- BIOS Information
- Operating System Information

Platform: Windows and cross-platform basic support
"""

import platform
import psutil
import subprocess
import json
import os


class HardwareInfo:

    def __init__(self):

        self.system = platform.system()

    # ==========================================
    # POWERSHELL COMMAND EXECUTOR
    # ==========================================

    def run_powershell(self, command):

        if self.system != "Windows":

            return None

        try:

            result = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    command
                ],
                capture_output=True,
                text=True,
                timeout=15,
                creationflags=getattr(
                    subprocess,
                    "CREATE_NO_WINDOW",
                    0
                )
            )

            if result.returncode != 0:

                return None

            output = result.stdout.strip()

            if not output:

                return None

            return output

        except (
            subprocess.TimeoutExpired,
            FileNotFoundError,
            OSError
        ):

            return None

    # ==========================================
    # CPU INFORMATION
    # ==========================================

    def get_cpu_info(self):

        cpu_name = platform.processor()

        if self.system == "Windows":

            command = (
                "Get-CimInstance Win32_Processor | "
                "Select-Object -First 1 -ExpandProperty Name"
            )

            detected_name = self.run_powershell(
                command
            )

            if detected_name:

                cpu_name = detected_name

        frequency = psutil.cpu_freq()

        if frequency:

            current_frequency = round(
                frequency.current, 2
            )

            max_frequency = round(
                frequency.max, 2
            )

        else:

            current_frequency = None

            max_frequency = None

        return {

            "name": cpu_name,

            "architecture": platform.machine(),

            "physical_cores": psutil.cpu_count(
                logical=False
            ),

            "logical_cores": psutil.cpu_count(
                logical=True
            ),

            "current_frequency_mhz": current_frequency,

            "maximum_frequency_mhz": max_frequency,

            "usage_percent": psutil.cpu_percent(
                interval=1
            ),

        }

    # ==========================================
    # GPU INFORMATION
    # ==========================================

    def get_gpu_info(self):

        if self.system != "Windows":

            return self.get_fallback_gpu_info()

        command = """
        Get-CimInstance Win32_VideoController |
        Select-Object Name, AdapterRAM, DriverVersion,
        VideoProcessor, VideoModeDescription |
        ConvertTo-Json -Compress
        """

        output = self.run_powershell(
            command
        )

        if not output:

            return []

        try:

            data = json.loads(output)

            if isinstance(data, dict):

                data = [data]

            gpu_list = []

            for gpu in data:

                adapter_ram = gpu.get(
                    "AdapterRAM"
                )

                if adapter_ram is not None:

                    memory_gb = round(
                        int(adapter_ram) / (1024 ** 3),
                        2
                    )

                else:

                    memory_gb = None

                gpu_list.append({

                    "name": gpu.get(
                        "Name", "Unknown"
                    ),

                    "memory_gb": memory_gb,

                    "driver_version": gpu.get(
                        "DriverVersion", "Unknown"
                    ),

                    "video_processor": gpu.get(
                        "VideoProcessor", "Unknown"
                    ),

                    "display_mode": gpu.get(
                        "VideoModeDescription", "Unknown"
                    ),

                    "memory_note": (
                        "Windows-reported adapter memory; "
                        "may not represent total shared GPU memory."
                    ),

                })

            return gpu_list

        except (
            json.JSONDecodeError,
            TypeError,
            ValueError
        ):

            return []

    # ==========================================
    # GPU FALLBACK
    # ==========================================

    def get_fallback_gpu_info(self):

        return [
            {
                "name": "GPU detection not available "
                        "on this platform.",
                "memory_gb": None,
                "driver_version": "Unknown",
                "video_processor": "Unknown",
                "display_mode": "Unknown",
                "memory_note": "Platform-specific detection required."
            }
        ]

    # ==========================================
    # RAM INFORMATION
    # ==========================================

    def get_ram_info(self):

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

    # ==========================================
    # MOTHERBOARD INFORMATION
    # ==========================================

    def get_motherboard_info(self):

        if self.system != "Windows":

            return {
                "manufacturer": "Not available",
                "model": "Not available",
                "product": "Not available"
            }

        command = """
        Get-CimInstance Win32_BaseBoard |
        Select-Object -First 1 Manufacturer,
        Product, Model |
        ConvertTo-Json -Compress
        """

        output = self.run_powershell(
            command
        )

        if not output:

            return {
                "manufacturer": "Unknown",
                "model": "Unknown",
                "product": "Unknown"
            }

        try:

            data = json.loads(output)

            return {

                "manufacturer": data.get(
                    "Manufacturer", "Unknown"
                ),

                "model": data.get(
                    "Model", "Unknown"
                ),

                "product": data.get(
                    "Product", "Unknown"
                ),

            }

        except (
            json.JSONDecodeError,
            AttributeError
        ):

            return {
                "manufacturer": "Unknown",
                "model": "Unknown",
                "product": "Unknown"
            }

    # ==========================================
    # BIOS INFORMATION
    # ==========================================

    def get_bios_info(self):

        if self.system != "Windows":

            return {
                "manufacturer": "Not available",
                "version": "Not available",
                "release_date": "Not available"
            }

        command = """
        Get-CimInstance Win32_BIOS |
        Select-Object -First 1 Manufacturer,
        SMBIOSBIOSVersion, ReleaseDate |
        ConvertTo-Json -Compress
        """

        output = self.run_powershell(
            command
        )

        if not output:

            return {
                "manufacturer": "Unknown",
                "version": "Unknown",
                "release_date": "Unknown"
            }

        try:

            data = json.loads(output)

            return {

                "manufacturer": data.get(
                    "Manufacturer", "Unknown"
                ),

                "version": data.get(
                    "SMBIOSBIOSVersion", "Unknown"
                ),

                "release_date": data.get(
                    "ReleaseDate", "Unknown"
                ),

            }

        except (
            json.JSONDecodeError,
            AttributeError
        ):

            return {
                "manufacturer": "Unknown",
                "version": "Unknown",
                "release_date": "Unknown"
            }

    # ==========================================
    # OPERATING SYSTEM INFORMATION
    # ==========================================

    def get_os_info(self):

        return {

            "system": platform.system(),

            "release": platform.release(),

            "version": platform.version(),

            "architecture": platform.architecture()[0],

            "machine": platform.machine(),

            "hostname": platform.node(),

            "python_version": platform.python_version(),

        }

    # ==========================================
    # COMPLETE HARDWARE REPORT
    # ==========================================

    def get_full_report(self):

        return {

            "cpu": self.get_cpu_info(),

            "gpu": self.get_gpu_info(),

            "ram": self.get_ram_info(),

            "motherboard": self.get_motherboard_info(),

            "bios": self.get_bios_info(),

            "operating_system": self.get_os_info(),

        }