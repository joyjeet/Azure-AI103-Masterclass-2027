# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/get-started-speech-translation
#          https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-translate-speech (file input, several targets)
# Needs: the resource and role of 01_text_to_speech_ssml.py, and the file that script writes.
# Environment: SPEECH_ENDPOINT
# Cost class: free tier possible (a few seconds of audio, two target languages).
# Clean-up: nothing is created.
import os
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk
from azure.identity import DefaultAzureCredential

WAV = Path(__file__).resolve().parent / "out" / "drying_fee.wav"

speech_translation_config = speechsdk.translation.SpeechTranslationConfig(
    token_credential=DefaultAzureCredential(), endpoint=os.environ["SPEECH_ENDPOINT"]
)
speech_translation_config.speech_recognition_language = "en-US"      # source: a full locale
for to_language in ("de", "it"):                                     # targets: language codes
    speech_translation_config.add_target_language(to_language)

audio_config = speechsdk.audio.AudioConfig(filename=str(WAV))
translation_recognizer = speechsdk.translation.TranslationRecognizer(
    translation_config=speech_translation_config, audio_config=audio_config
)
translation_recognition_result = translation_recognizer.recognize_once_async().get()

if translation_recognition_result.reason == speechsdk.ResultReason.TranslatedSpeech:
    print("Recognized: {}".format(translation_recognition_result.text))
    for language, text in translation_recognition_result.translations.items():
        print("Translated into '{}': {}".format(language, text))
elif translation_recognition_result.reason == speechsdk.ResultReason.NoMatch:
    print("No speech could be recognized: {}".format(translation_recognition_result.no_match_details))
elif translation_recognition_result.reason == speechsdk.ResultReason.Canceled:
    cancellation_details = translation_recognition_result.cancellation_details
    print("Speech Recognition canceled: {}".format(cancellation_details.reason))
    if cancellation_details.reason == speechsdk.CancellationReason.Error:
        print("Error details: {}".format(cancellation_details.error_details))
