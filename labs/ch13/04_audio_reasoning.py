# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/audio-completions-quickstart (Python, Microsoft Entra ID,
#          "Generate audio and text from audio input")
# Needs: a Foundry resource with a deployment of an audio-capable chat model, and the file written by 01_text_to_speech_ssml.py.
#        pip install openai azure-identity ; az login
# Environment: AZURE_OPENAI_ENDPOINT, AUDIO_MODEL_DEPLOYMENT_NAME
# Cost class: low: cents (a few seconds of audio in, a short spoken answer out).
# Clean-up: delete labs/ch13/out/analysis.wav when you finish.
# Run from the repository root with PYTHONPATH=src/python (the script imports the offline message builder).
import base64
import os
from pathlib import Path

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AzureOpenAI

from trailhead_ai.ch13_speech import audio_user_message

OUT = Path(__file__).resolve().parent / "out"
token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")

client = AzureOpenAI(
    azure_ad_token_provider=token_provider,
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_version="2025-01-01-preview",
)

question = "Which fee does the speaker mention, and how much is it? Then say how confident the speaker sounds."
completion = client.chat.completions.create(
    model=os.environ["AUDIO_MODEL_DEPLOYMENT_NAME"],
    modalities=["text", "audio"],
    audio={"voice": "alloy", "format": "wav"},
    messages=[audio_user_message(question, (OUT / "drying_fee.wav").read_bytes(), "wav")],
)

print(completion.choices[0].message.audio.transcript)

# Write the spoken answer to a file
wav_bytes = base64.b64decode(completion.choices[0].message.audio.data)
(OUT / "analysis.wav").write_bytes(wav_bytes)
