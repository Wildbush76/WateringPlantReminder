import time
from functools import lru_cache

from bleak import BleakClient

from ..app_settings import get_settings
from .data_processor import DataProcessor
from .server import Server


class ProbeServer:
    def __init__(self):
        self._settings = get_settings()
        self._ble_server: Server = Server(
            self._device_callback, self._settings.serviceUUID
        )
        self._last_read_time: float = time.time()
        self._data_processor = DataProcessor(self._settings.data_file)

    @property
    def last_read_time(self) -> float:
        return self._last_read_time

    @property
    def time_since_last_read(self) -> float:
        if self.last_read_time is not None:
            return time.time() - self.last_read_time
        return None

    async def start(self):
        await self._ble_server.start()

    async def stop(self):
        await self._ble_server.stop()

    async def clear_data(self) -> bool:
        return await self._data_processor.delete_data()

    async def _device_callback(self, device: BleakClient) -> None:
        self._last_read_time = time.time()
        _bytes = await device.read_gatt_char(self._settings.characteristicUUID)
        if _bytes is not None:
            reading = int.from_bytes(_bytes, byteorder="little")

            await self._data_processor.process_reading(reading)

        else:
            self._logger.warning(
                f"Failed to read characteristicUUID : {self._settings.characteristicUUID}"
            )


@lru_cache
def get_probe_server() -> ProbeServer:
    return ProbeServer()
