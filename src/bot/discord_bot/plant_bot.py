from __future__ import annotations

import asyncio
import logging
import signal
from typing import override

import discord
from discord.ext.commands import Bot
from discord.ext.logging import get_user_log_handler

from ..app_settings import AppSettings, get_settings
from ..util.probe_server import get_probe_server
from .plant_bot_commands import setup_plant_bot_commands
from .plant_bot_tasks import setupPlantBotTasks


class PlantBot(Bot):
    def __init__(self):
        intents = discord.Intents.default()
        discord.VoiceClient.warn_dave = False
        discord.VoiceClient.warn_nacl = False
        super().__init__("!", intents=intents, status=discord.Status.online)

        self._settings: AppSettings = get_settings()

        self._probe = get_probe_server()

        # setup logging
        self._logger = logging.getLogger(PlantBot.__name__)
        log_format = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )

        file_handler = logging.FileHandler(self._settings.log_file)
        file_handler.setFormatter(log_format)
        self._logger.addHandler(file_handler)

        discord_logger = get_user_log_handler(self, self._settings.owner)
        discord_logger.setLevel(logging.INFO)
        discord_logger.setFormatter(log_format)
        self._logger.addHandler(discord_logger)

    def run(self, token: str, *args, **kwargs) -> None:
        super().run(token, *args, **kwargs)

    @override
    async def setup_hook(self) -> None:
        self._logger.debug("setup hook Enter")

        self._logger.debug("Starting probe server")
        await self._probe.start()

        self._logger.debug("Setup commands")
        await setup_plant_bot_commands(self)
        await self.tree.sync()

        self._logger.debug("Setup tasks")
        await setupPlantBotTasks(self)

        self._logger.debug("Setting Up Signal Logger")
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, lambda: asyncio.create_task(self.shutdown()))

        self._logger.debug("setup hook Exit")
        self._logger.info("Bot Setup!")

    async def shutdown(self):
        self._logger.info("Shutting down")
        await self._probe.stop()
        await self.close()
