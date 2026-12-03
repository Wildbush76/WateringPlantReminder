import datetime

from discord.ext import commands, tasks

from ..util.probe_server import get_probe_server

# Define a specific UTC time for daily tasks (optional)
utc = datetime.UTC
daily_time = datetime.time(hour=12, minute=0, tzinfo=utc)


class PlantBotTasks(commands.Cog):
    _PROBE_WARN_TIME = 60 * 60  # Warn if its been > this time since reading a value

    def __init__(self, bot: commands.Bot):
        self._bot = bot
        self._probe = get_probe_server()
        self._check_probe_alive.start()

    def cog_unload(self):
        # Always cancel tasks when the cog is unloaded or reloaded
        self._check_probe_alive.cancel()

    @tasks.loop(hours=1)
    async def _check_probe_alive(self):
        time_since = self._probe.time_since_last_read
        if time_since > self._PROBE_WARN_TIME:
            await self._logger.warning(
                title="PROBE TIMEOUT",
                message=f"It has been {round(time_since)}s since a reading from the probe. Its battery may be dead",
            )


async def setupPlantBotTasks(bot: commands.Bot):
    await bot.add_cog(PlantBotTasks(bot))
