# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live-quickstart (Python, Microsoft Entra ID)
#          https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live-how-to-customize (phrase list, custom speech)
# This is the session set-up of the quickstart without microphone and speaker code. It connects, sends the session
# configuration, prints the event types it receives and stops after SESSION_UPDATED. Use the full quickstart for audio.
# Needs: a Foundry resource in a region that supports Voice Live. pip install "azure-ai-voicelive[aiohttp]" azure-identity ; az login
# Environment: AZURE_VOICELIVE_ENDPOINT, AZURE_VOICELIVE_MODEL (names used by the quickstart)
# Cost class: low: cents (a session without audio).
# Clean-up: the connection closes when the script ends.
import asyncio
import os

from azure.ai.voicelive.aio import connect
from azure.ai.voicelive.models import (
    AudioEchoCancellation,
    AudioNoiseReduction,
    AzureStandardVoice,
    InputAudioFormat,
    Modality,
    OutputAudioFormat,
    RequestSession,
    ServerEventType,
    ServerVad,
)
from azure.identity.aio import DefaultAzureCredential

INSTRUCTIONS = (
    "You are the voice assistant of Trailhead Gear Rentals. Answer in one or two short sentences. "
    "If you do not know a policy, say so and offer to connect a member of staff."
)


async def main():
    credential = DefaultAzureCredential()
    async with connect(
        endpoint=os.environ["AZURE_VOICELIVE_ENDPOINT"],
        credential=credential,
        model=os.environ["AZURE_VOICELIVE_MODEL"],
    ) as connection:
        session_config = RequestSession(
            modalities=[Modality.TEXT, Modality.AUDIO],
            instructions=INSTRUCTIONS,
            voice=AzureStandardVoice(name="en-US-Ava:DragonHDLatestNeural"),
            input_audio_format=InputAudioFormat.PCM16,
            output_audio_format=OutputAudioFormat.PCM16,
            turn_detection=ServerVad(threshold=0.5, prefix_padding_ms=400, silence_duration_ms=500),
            input_audio_echo_cancellation=AudioEchoCancellation(),
            input_audio_noise_reduction=AudioNoiseReduction(type="azure_deep_noise_suppression"),
        )
        await connection.session.update(session=session_config)

        async for event in connection:
            print("event:", event.type)
            if event.type == ServerEventType.SESSION_UPDATED:
                print("Session ready:", event.session.id)
                break
            if event.type == ServerEventType.ERROR:
                print("Error:", event.error.message)
                break
    await credential.close()


asyncio.run(main())
