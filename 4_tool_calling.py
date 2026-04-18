import logging

from dotenv import load_dotenv

load_dotenv()

from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    RoomInputOptions,
    WorkerOptions,
    cli,
)
from livekit.plugins import noise_cancellation, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel


import aiohttp

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

logger=logging.getLogger(__name__)


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="You are a helpful voice AI assistant.You can also look up the current weather for any location using the lookup_weather tool.",
        )

    @function_tool
    async def lookup_weather(self, context: RunContext, location: str) -> str:
        """Look up current weather information for the given location."""
        logger.info("Looking up weather for %s", location)

        try:
            return "weather is sunny and 75 degrees"
        except Exception as exc:
            logger.error("Error fetching weather: %s", exc)
            return "Weather service is temporarily unavailable."
        

    
async def entrypoint(ctx: JobContext):
    session = AgentSession(
        stt="deepgram/nova-3",
        llm="openai/gpt-4.1-mini",
        tts="cartesia/sonic-2",
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel()
    )

    await session.start(
        agent=Assistant(),
        room=ctx.room,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))