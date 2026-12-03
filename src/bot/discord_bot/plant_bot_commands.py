from __future__ import annotations

from logging import getLogger
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands

from ..app_settings import get_settings
from ..util.grapher import create_graph
from ..util.probe_server import get_probe_server


class PlantBotCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self._bot = bot
        self._logger = getLogger(PlantBotCommands.__name__)
        self._settings = get_settings()
        self._probe = get_probe_server()

    async def _send_file(
        self, interaction: discord.Interaction, file: Path, message: str | None = None
    ):
        if not file.exists():
            await interaction.response.send_message(f"File: {file.name} not found!")
            self._logger.warning(f"Send-File: Failed to file file: {file.name}")
            return
        file = discord.File(file)
        await interaction.response.send_message(content=message, file=file)

    @app_commands.command(name="create_graph")
    async def _create_graph(self, interaction: discord.Interaction) -> None:
        self._logger.debug("Creating graph")
        graph = await create_graph(self._settings.data_file)

        if graph is None:
            await interaction.response.send_message("Failed to make graph")
            return

        file = discord.File(fp=graph, filename="graph.png")

        embed = discord.embeds.Embed(
            colour=discord.Color.dark_green(), title="Plant Graph"
        )

        embed.set_image(url="attachment://graph.png")

        await interaction.response.send_message(embed=embed, file=file)

    @app_commands.command(name="dump_data")
    async def _data_dump(self, interaction: discord.Interaction):
        self._logger.debug("Dumping data")
        await self._send_file(interaction, self._settings.data_file, "Data file")

    @app_commands.command(name="dump_log")
    async def _log_dump(self, interaction: discord.Interaction):
        self._logger.debug("Dumping logs")
        await self._send_file(interaction, self._settings.log_file, "Log file")

    @app_commands.command(name="clear_log")
    async def _clear_logs(self, interaction: discord.Interaction):
        if self._settings.log_file.exists():
            self._settings.log_file.unlink()
            await interaction.response.send_message(content="Logs cleared")
        else:
            await interaction.response.send_message("No logs found")
        self._logger.debug("Clearing logs")

    @app_commands.command(name="clear_data")
    async def _clear_data(self, interaction: discord.Interaction):
        self._logger.debug("Clearing data")
        await self._probe.clear_data()
        await interaction.response.send_message(content="Data cleared")


async def setup_plant_bot_commands(bot: commands.Bot):
    await bot.add_cog(PlantBotCommands(bot))
