"""
nlp_voice_io.py
===============
Standalone Voice I/O module for the NLP & Voice Assistant pipeline.

Provides two independent, callable functions:

    speech_to_text(audio_path)  →  str
        Converts a WAV / FLAC audio file to a text string using the
        SpeechRecognition package (offline Sphinx engine by default,
        with an automatic Google Web API fallback).

    text_to_speech(text, output_path, engine, language, rate, volume)  →  str
        Converts a text string to spoken audio and saves it as an MP3
        (gTTS) or WAV (pyttsx3) file, then returns the file path.
        Callers invoke this function explicitly — it is never called
        automatically, so text-only users receive no audio overhead.

Design principles
-----------------
* 100 % independent — this file does NOT import any ML or NLP pipeline
  module.  It is imported by nlp_api_endpoints.py as a pure utility.
* Both functions are safe to call from any thread or async context via
  run_in_executor().
* Graceful degradation — missing optional libraries raise clear
  VoiceIOError exceptions with install instructions rather than
  crashing the whole server.

Dependencies (install what you need)
-------------------------------------
    pip install SpeechRecognition          # always required for STT
    pip install pocketsphinx               # optional — offline STT engine
    pip install pyaudio                    # required by pocketsphinx
    pip install pyttsx3                    # option A for TTS (offline)
    pip install gTTS                       # option B for TTS (online, better quality)

Place at:  Project Phase 5/Project Phase/nlp/nlp_voice_io.py
"""

from __future__ import annotations

import io
import logging
import os
import tempfile
from typing import Literal, Optional

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM EXCEPTION
# ─────────────────────────────────────────────────────────────────────────────

class VoiceIOError(RuntimeError):
    """
    Raised when a voice I/O operation cannot be completed.
    Carries a user-facing message and an optional install hint.
    """
    def __init__(self, message: str, install_hint: str = ""):
        super().__init__(message)
        self.install_hint = install_hint


# ─────────────────────────────────────────────────────────────────────────────
# SPEECH-TO-TEXT
# ─────────────────────────────────────────────────────────────────────────────

def speech_to_text(
    audio_path: str,
    language: str = "en-US",
    prefer_offline: bool = True,
) -> str:
    """
    Convert a WAV or FLAC audio file to a text string.

    Uses the SpeechRecognition package.  Engine selection:
      1. Sphinx  (offline, no internet required) — used when prefer_offline=True
         AND pocketsphinx is installed.
      2. Google Web Speech API (online fallback / default when Sphinx
         is unavailable or prefer_offline=False).

    Parameters
    ----------
    audio_path : str
        Absolute or relative path to a WAV or FLAC file.
    language : str
        BCP-47 language tag, e.g. "en-US", "en-IN".  Only used by
        the Google engine; Sphinx uses its bundled acoustic model.
    prefer_offline : bool
        When True, try the local Sphinx engine first before falling
        back to Google.  When False, go straight to Google.

    Returns
    -------
    str
        Transcribed text (stripped of leading/trailing whitespace).

    Raises
    ------
    VoiceIOError
        If SpeechRecognition is not installed, the file cannot be read,
        or transcription fails on all available engines.

    Example
    -------
    >>> text = speech_to_text("query.wav")
    >>> print(text)
    'Show the trend of monthly online orders this month'
    """
    # ── Import guard ──────────────────────────────────────────────────────────
    try:
        import speech_recognition as sr  # SpeechRecognition package
    except ImportError:
        raise VoiceIOError(
            "SpeechRecognition package is not installed.",
            install_hint="pip install SpeechRecognition"
        )

    if not os.path.isfile(audio_path):
        raise VoiceIOError(f"Audio file not found: {audio_path!r}")

    recognizer = sr.Recognizer()

    # ── Load audio ────────────────────────────────────────────────────────────
    try:
        with sr.AudioFile(audio_path) as source:
            # Adjust for ambient noise in the first 0.5 s of the clip
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.record(source)
    except Exception as exc:
        raise VoiceIOError(
            f"Could not read audio file '{audio_path}': {exc}",
            install_hint="Ensure the file is a valid WAV or FLAC."
        ) from exc

    # ── Engine 1: Sphinx (offline) ────────────────────────────────────────────
    if prefer_offline:
        try:
            text = recognizer.recognize_sphinx(audio_data)
            logger.info("STT (Sphinx/offline) transcribed: %r", text)
            return text.strip()
        except sr.UnknownValueError:
            logger.warning("Sphinx could not understand audio — trying Google fallback.")
        except sr.RequestError as exc:
            logger.warning("Sphinx engine error (%s) — trying Google fallback.", exc)
        except Exception as exc:
            # pocketsphinx not installed or other error — fall through silently
            logger.debug("Sphinx unavailable (%s) — switching to Google.", exc)

    # ── Engine 2: Google Web Speech API (online fallback) ─────────────────────
    try:
        text = recognizer.recognize_google(audio_data, language=language)
        logger.info("STT (Google/online) transcribed: %r", text)
        return text.strip()
    except sr.UnknownValueError:
        raise VoiceIOError(
            "Speech could not be understood. "
            "Please speak clearly into the microphone and try again."
        )
    except sr.RequestError as exc:
        raise VoiceIOError(
            f"Google Speech API request failed: {exc}. "
            "Check your internet connection or install pocketsphinx for offline use.",
            install_hint="pip install pocketsphinx pyaudio"
        ) from exc


# ─────────────────────────────────────────────────────────────────────────────
# TEXT-TO-SPEECH
# ─────────────────────────────────────────────────────────────────────────────

# Supported engine literals — used for type hints and validation
TTSEngine = Literal["pyttsx3", "gtts", "auto"]


def text_to_speech(
    text: str,
    output_path: Optional[str] = None,
    engine: TTSEngine = "auto",
    language: str = "en",
    rate: int = 150,
    volume: float = 1.0,
) -> str:
    """
    Convert a text string to spoken audio and save to a file.

    This function is OPTIONAL and must be called explicitly by the
    caller.  The NLP pipeline never calls it automatically — users
    who only want text output are unaffected.

    Engine selection when engine="auto"
    ------------------------------------
      1. pyttsx3  (offline, zero latency, monotone voice)
      2. gTTS     (online, natural voice, requires internet)
    The first successfully imported engine is used.

    Parameters
    ----------
    text : str
        The text to be spoken.  Long texts are supported.
    output_path : str or None
        Destination file path.  Extension determines format:
          .mp3  → used automatically with gTTS
          .wav  → used automatically with pyttsx3
        If None, a temp file is created in the system temp directory
        and its path is returned.
    engine : "pyttsx3" | "gtts" | "auto"
        Force a specific engine or let the function choose ("auto").
    language : str
        BCP-47 language code, e.g. "en", "en-us", "hi".
        Passed to gTTS; pyttsx3 uses its system voice (language
        selection via system voice settings).
    rate : int
        Words per minute — only applies to the pyttsx3 engine.
        Typical range: 100 (slow) – 200 (fast).  Default: 150.
    volume : float
        Volume from 0.0 (silent) to 1.0 (full).  Only for pyttsx3.

    Returns
    -------
    str
        Absolute path to the generated audio file.

    Raises
    ------
    VoiceIOError
        If no TTS engine is available, text is empty, or synthesis fails.

    Example — save to a specific file
    ----------------------------------
    >>> path = text_to_speech(
    ...     "The average monthly income is 54882 rupees.",
    ...     output_path="response.mp3",
    ...     engine="gtts",
    ...     language="en",
    ... )
    >>> print(path)   # "response.mp3"

    Example — let the function choose engine and temp path
    -------------------------------------------------------
    >>> path = text_to_speech("Hello! Here is your analysis.")
    >>> print(path)   # e.g. "/tmp/tts_abc123.mp3"

    Example — use from the API endpoint
    -------------------------------------
    >>> audio_path = text_to_speech(result["nl_response"])
    >>> # Return audio_path to the client, or encode as base64:
    >>> import base64
    >>> audio_b64 = base64.b64encode(open(audio_path, "rb").read()).decode()
    """
    if not text or not text.strip():
        raise VoiceIOError("text_to_speech() received empty text — nothing to synthesise.")

    engine = engine.lower()  # type: ignore[assignment]
    if engine not in ("pyttsx3", "gtts", "auto"):
        raise VoiceIOError(
            f"Unknown engine {engine!r}. Choose 'pyttsx3', 'gtts', or 'auto'."
        )

    # ── Choose engine ─────────────────────────────────────────────────────────
    if engine == "auto":
        engine = _detect_available_engine()

    # ── Dispatch ──────────────────────────────────────────────────────────────
    if engine == "pyttsx3":
        return _tts_pyttsx3(text, output_path, rate=rate, volume=volume)
    else:  # gtts
        return _tts_gtts(text, output_path, language=language)


# ── Internal: pyttsx3 engine ──────────────────────────────────────────────────

def _tts_pyttsx3(
    text: str,
    output_path: Optional[str],
    rate: int,
    volume: float,
) -> str:
    """Synthesise speech using pyttsx3 (offline). Returns file path."""
    try:
        import pyttsx3  # type: ignore
    except ImportError:
        raise VoiceIOError(
            "pyttsx3 is not installed.",
            install_hint="pip install pyttsx3"
        )

    # Determine output path
    if output_path is None:
        fd, output_path = tempfile.mkstemp(suffix=".wav", prefix="tts_")
        os.close(fd)
    else:
        # pyttsx3 works best with .wav; warn if caller requested .mp3
        if output_path.lower().endswith(".mp3"):
            logger.warning(
                "pyttsx3 cannot write MP3 natively. "
                "Saving as WAV — rename the file or switch to gTTS for MP3."
            )
            output_path = output_path[:-4] + ".wav"

    try:
        tts_engine = pyttsx3.init()
        tts_engine.setProperty("rate", rate)
        tts_engine.setProperty("volume", max(0.0, min(1.0, volume)))
        tts_engine.save_to_file(text, output_path)
        tts_engine.runAndWait()
        logger.info("TTS (pyttsx3) saved to: %s", output_path)
        return os.path.abspath(output_path)
    except Exception as exc:
        raise VoiceIOError(f"pyttsx3 synthesis failed: {exc}") from exc


# ── Internal: gTTS engine ─────────────────────────────────────────────────────

def _tts_gtts(
    text: str,
    output_path: Optional[str],
    language: str,
) -> str:
    """Synthesise speech using gTTS (online, natural voice). Returns file path."""
    try:
        from gtts import gTTS  # type: ignore
    except ImportError:
        raise VoiceIOError(
            "gTTS is not installed.",
            install_hint="pip install gTTS"
        )

    if output_path is None:
        fd, output_path = tempfile.mkstemp(suffix=".mp3", prefix="tts_")
        os.close(fd)

    try:
        tts = gTTS(text=text.strip(), lang=language, slow=False)
        tts.save(output_path)
        logger.info("TTS (gTTS) saved to: %s", output_path)
        return os.path.abspath(output_path)
    except Exception as exc:
        raise VoiceIOError(
            f"gTTS synthesis failed: {exc}. "
            "Check your internet connection or use engine='pyttsx3' for offline TTS."
        ) from exc


# ── Internal: engine auto-detection ──────────────────────────────────────────

def _detect_available_engine() -> str:
    """
    Return the name of the first available TTS engine.
    Preference: pyttsx3 (offline, no latency) → gTTS (online).
    """
    try:
        import pyttsx3  # type: ignore  # noqa: F401
        return "pyttsx3"
    except ImportError:
        pass

    try:
        from gtts import gTTS  # type: ignore  # noqa: F401
        return "gtts"
    except ImportError:
        pass

    raise VoiceIOError(
        "No TTS engine is available. Install at least one:",
        install_hint=(
            "  Offline (recommended): pip install pyttsx3\n"
            "  Online  (better voice): pip install gTTS"
        )
    )


# ─────────────────────────────────────────────────────────────────────────────
# CONVENIENCE: base64 helpers (used by the API endpoint)
# ─────────────────────────────────────────────────────────────────────────────

def text_to_speech_base64(
    text: str,
    engine: TTSEngine = "auto",
    language: str = "en",
    rate: int = 150,
    volume: float = 1.0,
) -> tuple[str, str]:
    """
    Synthesise speech and return (audio_base64, mime_type) without
    writing a permanent file.  Useful for embedding audio directly in
    an API JSON response.

    Returns
    -------
    tuple[str, str]
        (base64-encoded audio bytes as a UTF-8 string,
         MIME type — "audio/mpeg" for MP3 / "audio/wav" for WAV)

    Example
    -------
    >>> b64, mime = text_to_speech_base64("Hello from the assistant.")
    >>> # In an API response:
    >>> {"audio_base64": b64, "audio_mime": mime}
    >>> # In HTML:
    >>> f'<audio controls src="data:{mime};base64,{b64}"></audio>'
    """
    import base64

    tmp_path = text_to_speech(
        text=text,
        output_path=None,   # write to temp file
        engine=engine,
        language=language,
        rate=rate,
        volume=volume,
    )

    try:
        with open(tmp_path, "rb") as fh:
            raw_bytes = fh.read()
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

    audio_b64 = base64.b64encode(raw_bytes).decode("utf-8")
    mime = "audio/mpeg" if tmp_path.lower().endswith(".mp3") else "audio/wav"
    return audio_b64, mime


# ─────────────────────────────────────────────────────────────────────────────
# SELF-TEST  (python nlp_voice_io.py)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    print("=" * 60)
    print("nlp_voice_io.py  —  SELF TEST")
    print("=" * 60)

    # ── TTS test ──────────────────────────────────────────────────────────────
    sample_text = (
        "Here is what the trend looks like for Monthly Online Orders. "
        "The average is 22.63 orders per month. "
        "The overall trend is increasing. "
        "Would you like to compare this trend across genders?"
    )

    print("\n[1] Text-to-Speech (auto engine)")
    try:
        path = text_to_speech(sample_text, output_path="test_output.mp3")
        print(f"    OK  →  saved to: {path}")
    except VoiceIOError as e:
        print(f"    SKIP: {e}")
        if e.install_hint:
            print(f"    Install: {e.install_hint}")

    print("\n[2] Text-to-Speech → base64")
    try:
        b64, mime = text_to_speech_base64(sample_text)
        print(f"    OK  →  mime={mime}, b64 length={len(b64)} chars")
    except VoiceIOError as e:
        print(f"    SKIP: {e}")
        if e.install_hint:
            print(f"    Install: {e.install_hint}")

    # ── STT test ──────────────────────────────────────────────────────────────
    print("\n[3] Speech-to-Text")
    test_wav = sys.argv[1] if len(sys.argv) > 1 else None
    if test_wav:
        try:
            transcription = speech_to_text(test_wav)
            print(f"    OK  →  transcribed: {transcription!r}")
        except VoiceIOError as e:
            print(f"    ERROR: {e}")
            if e.install_hint:
                print(f"    Install: {e.install_hint}")
    else:
        print("    SKIP: pass a WAV file path as argv[1] to test STT")
        print("    e.g.:  python nlp_voice_io.py query.wav")

    print("\n" + "=" * 60)
