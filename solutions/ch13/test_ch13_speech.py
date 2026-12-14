"""Tests for the chapter 13 offline helpers in trailhead_ai.ch13_speech."""
import base64
import xml.etree.ElementTree as ET

import pytest

from trailhead_ai.ch13_speech import SSML_NS, audio_user_message, build_ssml, choose_transcription, transcription_config

VOICE = "en-US-Ava:DragonHDLatestNeural"   # the voice name used in the documentation's examples


def test_ssml_is_well_formed_with_speak_root_and_one_voice():
    root = ET.fromstring(build_ssml("A wet tent incurs a drying fee of 12 euros.", VOICE))
    assert root.tag == f"{{{SSML_NS}}}speak"
    assert root.attrib["version"] == "1.0"
    assert root.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == "en-US"
    voices = root.findall(f"{{{SSML_NS}}}voice")
    assert len(voices) == 1 and voices[0].attrib["name"] == VOICE
    assert voices[0].text == "A wet tent incurs a drying fee of 12 euros."


def test_ssml_escapes_text():
    ssml = build_ssml("Smith & Sons <urgent>", VOICE)
    assert "Smith &amp; Sons &lt;urgent&gt;" in ssml
    assert ET.fromstring(ssml).find(f"{{{SSML_NS}}}voice").text == "Smith & Sons <urgent>"


def test_ssml_rate_and_pause():
    root = ET.fromstring(build_ssml("Your booking is confirmed.", VOICE, rate="-10%", pause_ms=300))
    voice = root.find(f"{{{SSML_NS}}}voice")
    assert [child.tag.split("}")[1] for child in voice] == ["break", "prosody"]
    assert voice[0].attrib["time"] == "300ms"
    assert voice[1].attrib["rate"] == "-10%" and voice[1].text == "Your booking is confirmed."


def test_ssml_rejects_empty_input():
    with pytest.raises(ValueError):
        build_ssml("   ", VOICE)
    with pytest.raises(ValueError):
        build_ssml("Hello", "")
    with pytest.raises(ValueError):
        build_ssml("Hello", VOICE, pause_ms=-1)


def test_transcription_config_with_phrase_list():
    config = transcription_config(language="en", phrase_list=["Ridgeline", " Frostline ", ""])
    assert config == {"session": {"input_audio_transcription": {
        "model": "azure-speech", "language": "en", "phrase_list": ["Ridgeline", "Frostline"]}}}


def test_transcription_config_with_custom_speech_endpoint_ids():
    config = transcription_config(language="en", custom_speech={"de-DE": "endpoint-id-1"})
    assert config["session"]["input_audio_transcription"]["custom_speech"] == {"de-DE": "endpoint-id-1"}
    with pytest.raises(ValueError, match="no endpoint ID for de-DE"):
        transcription_config(custom_speech={"de-DE": ""})
    with pytest.raises(ValueError, match="at most 10 locales"):
        transcription_config(custom_speech={f"l{i}": "id" for i in range(11)})


def test_audio_user_message_has_a_text_part_and_a_base64_audio_part():
    message = audio_user_message("What does the caller want?", b"RIFF....WAVE")
    assert message["role"] == "user"
    text_part, audio_part = message["content"]
    assert text_part == {"type": "text", "text": "What does the caller want?"}
    assert audio_part["type"] == "input_audio"
    assert audio_part["input_audio"]["format"] == "wav"
    assert base64.b64decode(audio_part["input_audio"]["data"]) == b"RIFF....WAVE"


def test_audio_user_message_size_limits():
    with pytest.raises(ValueError, match="empty"):
        audio_user_message("x", b"")
    with pytest.raises(ValueError, match="20 MB"):
        audio_user_message("x", bytes(20 * 1024 * 1024 + 1))


def test_choose_transcription_follows_the_scenario_table():
    assert choose_transcription(live_stream=True) == "real-time"
    assert choose_transcription(live_stream=False) == "fast"
    assert choose_transcription(live_stream=False, large_stored_volume=True) == "batch"
