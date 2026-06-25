from datetime import datetime
import logging

import psutil
from shutil import disk_usage

from src.schemas import SystemInfoResults


log = logging.getLogger("mcp_raspi.raspi_info")


def _bytes_to_gb(value: int) -> float:
    return round(value / (1024**3), 2)


async def system_info() -> SystemInfoResults:
    log.info(f"Running system info at: {datetime.now()}")
    disk = disk_usage("/")
    used_disk_gb = _bytes_to_gb(disk.used)
    free_disk_gb = _bytes_to_gb(disk.free)

    memory = psutil.virtual_memory()
    used_ram_gb = _bytes_to_gb(memory.used)
    free_ram_gb = _bytes_to_gb(memory.available)

    temperature_c = None
    temperature_sensor = None

    try:
        temps = psutil.sensors_temperatures()

        for sensor_name, entries in temps.items():
            for entry in entries:
                if entry.current is not None:
                    temperature_c = round(entry.current, 1)
                    temperature_sensor = sensor_name
                    raise StopIteration
    except StopIteration:
        pass
    except Exception as exc:
        log.error(f"Fetching system info failed at: {datetime.now()} with error: {exc}")
        pass

    return SystemInfoResults(
        used_disk_gb=used_disk_gb,
        free_disk_gb=free_disk_gb,
        used_ram_gb=used_ram_gb,
        free_ram_gb=free_ram_gb,
        temperature_c=temperature_c,
        temperature_sensor=temperature_sensor,
    )
