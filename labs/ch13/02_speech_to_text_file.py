# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/get-started-speech-to-text
#          https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-recognize-speech (file input, endpoint_id)
#          https://learn.microsoft.com/en-us/azure/ai-services/speech-service/improve-accuracy-phrase-list
# Needs: the resource and role of 01_text_to_speech_ssml.py, and the file that script writes.
# Environment: SPEECH_ENDPOINT ; optional CUSTOM_SPEECH_ENDPOINT_ID (a deployed custom speech model)
# Cost class: free tier possible (a few seconds of audio).
# Clean-up: nothing is created. A custom speech endpoint, if you deployed one, is billed while it is hosted.
import os
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk
from azure.identity import DefaultAzureCredential

WAV = Path(__file__).resolve().parent / "out" / "drying_fee.wav"

speech_config = speechsdk.SpeechConfig(token_credential=DefaultAzureCredential(), endpoint=os.environ["SPEECH_ENDPOINT"])
speech_config.speech_recognition_language = "en-US"
if os.environ.get("CUSTOM_SPEECH_ENDPOINT_ID"):
    speech_config.endpoint_id = os.environ["CUSTOM_SPEECH_ENDPOINT_ID"]   # use the custom model's endpoint

audio_config = speechsdk.audio.AudioConfig(filename=str(WAV))
speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

# Phrase list: runtime hints for product names. No training is needed.
phrase_list_grammar = speechsdk.PhraseListGrammar.from_recognizer(speech_recognizer)
for phrase in ("Ridgeline", "Frostline", "Trailhead Gear Rentals"):
    phrase_list_grammar.addPhrase(phrase)

speech_recognition_result = speech_recognizer.recognize_once_async().get()

if speech_recognition_result.reason == speechsdk.ResultReason.RecognizedSpeech:
    print("Recognized: {}".format(speech_recognition_result.text))
elif speech_recognition_result.reason == speechsdk.ResultReason.NoMatch:
    print("No speech could be recognized: {}".format(speech_recognition_result.no_match_details))
elif speech_recognition_result.reason == speechsdk.ResultReason.Canceled:
    cancellation_details = speech_recognition_result.cancellation_details
    print("Speech Recognition canceled: {}".format(cancellation_details.reason))
    if cancellation_details.reason == speechsdk.CancellationReason.Error:
        print("Error details: {}".format(cancellation_details.error_details))
