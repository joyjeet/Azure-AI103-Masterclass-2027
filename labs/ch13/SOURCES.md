# Chapter 13 sources (all read on 2026-12-14; "page date" is the page's `updated_at` value)

| URL | Page date | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-to-text | 2026-11-30 | Real-time, fast and batch transcription; the scenario table; phrase lists, diarization; fast transcription model options |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/get-started-speech-to-text | 2026-11-30 | `SpeechConfig`, `SpeechRecognizer`, `recognize_once_async` (one utterance, up to 30 seconds or until silence), result reasons |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-recognize-speech | 2026-11-30 | `AudioConfig(filename=...)`, continuous recognition with events, `speech_config.endpoint_id` for a custom endpoint |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/get-started-text-to-speech | 2026-11-30 | `SpeechSynthesizer`, `speak_text_async`, `speech_synthesis_voice_name`, the example voice name, result reasons |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-speech-synthesis | 2026-11-30 | `speak_ssml_async`, the `speak` root, file output with `AudioOutputConfig(filename=...)` |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-structure | 2026-11-30 | SSML elements (`voice`, `prosody`, `break`, `phoneme`, `lexicon`), the namespace, quoted attribute values |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-configure-azure-ad-auth | 2026-07-22 | `SpeechConfig(token_credential=..., endpoint=<custom domain>)`, the same for `SpeechTranslationConfig`; Speech User and Speech Contributor roles |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live | 2026-11-30 | What Voice Live is, features, Realtime API compatibility, WebSocket events, function calling |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live-quickstart | 2026-11-30 | Python: `connect(endpoint, credential, model)`, `RequestSession`, `AzureStandardVoice`, `ServerVad`, `session.update`, `ServerEventType`, environment variable names |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live-agents-quickstart | 2026-11-30 | Agent configuration with `agent_name` and `project_name` passed to `connect` |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/voice-live-how-to-customize | 2026-12-09 | `input_audio_transcription` with `phrase_list` and `custom_speech` (locale to endpoint ID, at most 10 languages, same resource) |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/improve-accuracy-phrase-list | 2026-11-30 | Phrase list is a runtime feature, no training, not with batch transcription; `PhraseListGrammar.from_recognizer`, `addPhrase` |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/custom-speech-overview | 2026-11-30 | What custom speech trains on; deployment to a custom endpoint; batch needs no hosted endpoint |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-custom-speech-evaluate-data | 2026-11-30 | WER definition and formula; portal multiplies by 100; quality bands; meaning of deletion and insertion errors |
| https://learn.microsoft.com/en-us/azure/foundry/openai/audio-completions-quickstart | 2026-11-24 | Audio chat completions: `input_audio` content part, `modalities`, `audio` setting, `message.audio.transcript` and `.data`, modality table, 20 MB limit |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-translation | 2026-11-30 | Standard real-time translation, Live Interpreter, two target languages in one call |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/get-started-speech-translation | 2026-11-30 | `SpeechTranslationConfig`, `add_target_language`, `TranslationRecognizer`, `translations` |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-translate-speech | 2026-11-30 | File input; event-based synthesis works with a single target; `voice_name` |
| https://learn.microsoft.com/en-us/azure/ai-services/speech-service/llm-speech | 2026-11-30 | Azure LLM Speech through enhanced mode of fast transcription; `task: translate` with `targetLanguage` |
| https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 | 2026-11-30 | Wording of objectives D4.5 to D4.8 |

Not confirmed, and therefore not taught as fact:
- Custom prompting for Azure LLM Speech. The page's feature table marks "Custom prompting" as not available, while
  the same page shows a request with a `prompt` field. The chapter does not teach or ask about it.
- The Python phrase-list sample on the phrase list page mixes `phrase_list_grammar.addPhrase` with
  `phraseList.setWeight`; the lab uses only `addPhrase`.
- Whether `DefaultAzureCredential` (instead of the `InteractiveBrowserCredential` shown) works with every Speech SDK
  object; the page says to use "an appropriate instance of TokenCredential".
