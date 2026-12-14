# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/get-started-text-to-speech
#          https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-speech-synthesis (speak_ssml_async, file output)
#          https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-configure-azure-ad-auth (token_credential)
# Needs: a Foundry resource (or a Speech resource) with a custom domain, and the Cognitive Services Speech User role.
#        pip install azure-cognitiveservices-speech azure-identity ; az login
# Environment: SPEECH_ENDPOINT, for example https://<resource-name>.cognitiveservices.azure.com/
# Cost class: free tier possible (one short sentence).
# Clean-up: delete labs/ch13/out/drying_fee.wav when you finish.
# Run from the repository root with PYTHONPATH=src/python (the script imports the offline SSML builder).
import os
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk
from azure.identity import DefaultAzureCredential

from trailhead_ai.ch13_speech import build_ssml

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)

speech_config = speechsdk.SpeechConfig(token_credential=DefaultAzureCredential(), endpoint=os.environ["SPEECH_ENDPOINT"])
audio_config = speechsdk.audio.AudioOutputConfig(filename=str(OUT / "drying_fee.wav"))
speech_synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_config)

# The agent's text reply becomes SSML: one voice, a short pause, a slightly slower rate.
ssml = build_ssml(
    "Tents must be returned dry. A wet tent incurs a drying fee of 12 euros.",
    voice="en-US-Ava:DragonHDLatestNeural",
    rate="-10%",
    pause_ms=300,
)
speech_synthesis_result = speech_synthesizer.speak_ssml_async(ssml).get()

if speech_synthesis_result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
    print("Speech synthesized to", OUT / "drying_fee.wav")
elif speech_synthesis_result.reason == speechsdk.ResultReason.Canceled:
    cancellation_details = speech_synthesis_result.cancellation_details
    print("Speech synthesis canceled: {}".format(cancellation_details.reason))
    if cancellation_details.reason == speechsdk.CancellationReason.Error:
        print("Error details: {}".format(cancellation_details.error_details))
