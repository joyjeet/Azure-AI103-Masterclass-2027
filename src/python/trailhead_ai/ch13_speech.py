"""Chapter 13 offline helpers: speech request shapes. No Azure calls and no audio devices are used here.

The shapes follow the public documentation read on 2026-12-14 (see labs/ch13/SOURCES.md):
- SSML document structure: `speak` root, `voice`, `prosody`, `break`.
- Voice Live `session.update`: `input_audio_transcription` with `phrase_list` and `custom_speech`.
- Audio chat completions: a user message with a text part and an `input_audio` part (base64 data and a format).
- Speech to text: the "Choose a transcription option" table (real-time, fast, batch).
"""
from __future__ import annotations

import base64
from xml.sax.saxutils import escape, quoteattr

SSML_NS = "http://www.w3.org/2001/10/synthesis"
MAX_AUDIO_BYTES = 20 * 1024 * 1024      # documented maximum audio file size for audio chat completions
MAX_VOICE_LIVE_LOCALES = 10             # documented maximum number of languages in one Voice Live configuration


def build_ssml(text, voice, lang="en-US", rate=None, pause_ms=None):
    """Return an SSML document that speaks `text` with one voice.

    `rate` is a prosody rate such as "-10%" or "slow". `pause_ms` adds a break before the text.
    The text is escaped, so a customer name such as "Smith & Sons" cannot break the XML.
    """
    if not text or not text.strip():
        raise ValueError("text is empty")
    if not voice:
        raise ValueError("voice is required")
    if pause_ms is not None and pause_ms < 0:
        raise ValueError("pause_ms cannot be negative")
    body = escape(text.strip())
    if rate:
        body = f"<prosody rate={quoteattr(rate)}>{body}</prosody>"
    if pause_ms:
        body = f'<break time="{int(pause_ms)}ms" />{body}'
    return (
        f'<speak version="1.0" xmlns="{SSML_NS}" xml:lang={quoteattr(lang)}>'
        f"<voice name={quoteattr(voice)}>{body}</voice></speak>"
    )


def transcription_config(language=None, phrase_list=None, custom_speech=None):
    """Build the `input_audio_transcription` part of a Voice Live session configuration.

    `phrase_list` is a list of words that need no training. `custom_speech` maps a locale code to the
    endpoint ID of a deployed custom speech model (the endpoint ID, not the model ID).
    """
    config = {"model": "azure-speech"}
    if language:
        config["language"] = language
    if phrase_list:
        config["phrase_list"] = [p.strip() for p in phrase_list if p and p.strip()]
    if custom_speech:
        if len(custom_speech) > MAX_VOICE_LIVE_LOCALES:
            raise ValueError(f"at most {MAX_VOICE_LIVE_LOCALES} locales")
        for locale, endpoint_id in custom_speech.items():
            if not endpoint_id:
                raise ValueError(f"no endpoint ID for {locale}")
        config["custom_speech"] = dict(custom_speech)
    return {"session": {"input_audio_transcription": config}}


def audio_user_message(prompt, audio_bytes, audio_format="wav"):
    """Build the user message of an audio chat completion: one text part and one `input_audio` part."""
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise ValueError("audio is larger than 20 MB")
    if not audio_bytes:
        raise ValueError("audio is empty")
    return {
        "role": "user",
        "content": [
            {"type": "text", "text": prompt},
            {"type": "input_audio",
             "input_audio": {"data": base64.b64encode(audio_bytes).decode("utf-8"), "format": audio_format}},
        ],
    }


def choose_transcription(live_stream, large_stored_volume=False):
    """Pick the transcription option from the documented scenario table.

    Live audio (captions, a voice agent) -> real-time. A stored file that needs a quick answer -> fast.
    Large volumes of stored audio (post-call analytics) -> batch.
    """
    if live_stream:
        return "real-time"
    return "batch" if large_stored_volume else "fast"
