"""
nlp_api_endpoints.py
====================
FastAPI router that adds conversational NLP endpoints to the existing API.

This file only adds NEW endpoints — it does NOT modify api_main.py.
It is included by api_main.py using FastAPI's APIRouter.

HOW TO WIRE INTO api_main.py (add these 2 lines to the existing api_main.py):
  from nlp.nlp_api_endpoints import nlp_router
  app.include_router(nlp_router)

Voice I/O summary
-----------------
  VOICE INPUT  (STT):  POST /chat/voice
      Upload a WAV or FLAC file.
      speech_to_text() from nlp_voice_io.py transcribes it using the
      SpeechRecognition package — offline Sphinx engine first, Google
      Web API as automatic fallback.

  VOICE OUTPUT (TTS):  call text_to_speech() directly in your code, OR
      use POST /chat/query?speak=true / POST /chat/voice?speak=true.
      When speak=true the response includes:
        audio_base64  — MP3 or WAV encoded as a base64 string
        audio_mime    — "audio/mpeg" or "audio/wav"
      The TTS function is NEVER called unless the caller requests it,
      so text-only users have zero audio overhead.

Endpoints
---------
  POST /chat/query   — text  → NL response + chart (+ optional audio)
  POST /chat/voice   — audio → NL response + chart (+ optional audio)
  GET  /chat/history — conversation history for this session
  POST /chat/reset   — clear conversation session
  POST /chat/speak   — synthesise any text string → audio file / base64

Place at: Project Phase 5/Project Phase/nlp/nlp_api_endpoints.py
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys
import tempfile
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

# ── Path setup ────────────────────────────────────────────────────────────────
_NLP_DIR     = os.path.dirname(os.path.abspath(__file__))
_PROJECT_DIR = os.path.dirname(_NLP_DIR)
_SRC_DIR     = os.path.join(_PROJECT_DIR, "src")

for _p in (_SRC_DIR, _NLP_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ── NLP + Voice I/O imports ───────────────────────────────────────────────────
from nlp_pipeline import run_nlp_pipeline, ConversationManager   # NLP pipeline
from nlp_voice_io import (                                        # Voice I/O module
    speech_to_text,
    text_to_speech,
    text_to_speech_base64,
    VoiceIOError,
)

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# ROUTER + SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────

nlp_router    = APIRouter(prefix="/chat", tags=["Conversational NLP"])
_conversation = ConversationManager()   # single-session; key by session_id for multi-user
_system       = None


def _get_system():
    global _system
    if _system is not None:
        return _system
    try:
        from train_intelligent_system import IntelligentQuerySystem
        model_path = os.path.join(_PROJECT_DIR, "models", "intelligent_query_system.pkl")
        data_path  = os.path.join(_PROJECT_DIR, "data",   "cleaned_data.csv")
        _system    = IntelligentQuerySystem.load(model_path, data_path)
        logger.info("Intelligent query system loaded successfully.")
        return _system
    except Exception as exc:
        logger.error("Failed to load IntelligentQuerySystem: %s", exc)
        return None


# ─────────────────────────────────────────────────────────────────────────────
# PYDANTIC MODELS
# ─────────────────────────────────────────────────────────────────────────────

class ChatQueryInput(BaseModel):
    """Request body for POST /chat/query."""
    query:                  str  = Field(..., description="Natural language query text.")
    generate_visualization: bool = Field(True,  description="Whether to generate a chart.")


class ChatResponse(BaseModel):
    """
    Response for /chat/query and /chat/voice.

    audio_base64 and audio_mime are only populated when ?speak=true.
    Embed audio in HTML:
        <audio controls src="data:{audio_mime};base64,{audio_base64}"></audio>
    """
    query:          str
    intent:         str
    nl_response:    str
    image_base64:   Optional[str] = None   # PNG chart as base64
    visualization:  Optional[str] = None   # e.g. "Line Chart"
    follow_up:      Optional[str] = None   # suggested next question
    entities:       Dict[str, Any]         # time / region / metric
    timestamp:      str
    # ── Voice output (populated only when ?speak=true) ────────────────────────
    audio_base64:   Optional[str] = None   # MP3 or WAV as base64
    audio_mime:     Optional[str] = None   # "audio/mpeg" | "audio/wav"


class HistoryResponse(BaseModel):
    turn_count: int
    summary:    str
    history:    list


class SpeakInput(BaseModel):
    """Request body for POST /chat/speak."""
    text:      str   = Field(...,    description="Text to synthesise.")
    engine:    str   = Field("auto", description="'pyttsx3', 'gtts', or 'auto'.")
    language:  str   = Field("en",   description="BCP-47 language code, e.g. 'en', 'hi'.")
    rate:      int   = Field(150,    description="Words per minute (pyttsx3 only).")
    volume:    float = Field(1.0,    description="Volume 0.0-1.0 (pyttsx3 only).")
    as_base64: bool  = Field(False,  description="Return base64 JSON instead of file download.")


class SpeakResponse(BaseModel):
    audio_base64: str
    audio_mime:   str
    engine_used:  str


# ─────────────────────────────────────────────────────────────────────────────
# INTERNAL HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _build_chat_response(result: dict, speak: bool) -> ChatResponse:
    """
    Assemble ChatResponse from pipeline result.
    If speak=True, call text_to_speech_base64() and embed audio in the response.
    TTS failure is non-fatal — the text response is always returned.
    """
    audio_b64: Optional[str] = None
    audio_mime: Optional[str] = None

    if speak:
        try:
            audio_b64, audio_mime = text_to_speech_base64(
                text   = result["nl_response"],
                engine = "auto",
                language="en",
            )
        except VoiceIOError as exc:
            logger.warning("TTS skipped: %s  Hint: %s", exc, exc.install_hint)

    return ChatResponse(
        query         = result["query"],
        intent        = result["intent"],
        nl_response   = result["nl_response"],
        image_base64  = result["image_base64"],
        visualization = result["visualization"],
        follow_up     = result["follow_up"],
        entities      = result["entities"],
        timestamp     = result["timestamp"],
        audio_base64  = audio_b64,
        audio_mime    = audio_mime,
    )


# ─────────────────────────────────────────────────────────────────────────────
# ENDPOINTS
# ─────────────────────────────────────────────────────────────────────────────

# ── POST /chat/query ──────────────────────────────────────────────────────────

@nlp_router.post(
    "/query",
    response_model=ChatResponse,
    summary="Text query -> NL response + chart (+ optional voice output)",
)
async def chat_text_query(
    input_data: ChatQueryInput,
    speak: bool = Query(
        False,
        description=(
            "Set true to receive synthesised audio in audio_base64 + audio_mime. "
            "Requires pyttsx3 or gTTS to be installed."
        ),
    ),
):
    """
    Main conversational text endpoint.

    **Input:** JSON body with a natural language `query` string.

    **Output (always present):**
    - `nl_response`  — human-readable answer
    - `image_base64` — PNG chart as base64
    - `follow_up`    — suggested next question
    - `entities`     — extracted time, region, metric

    **Output (only when `?speak=true`):**
    - `audio_base64` — spoken audio as base64
    - `audio_mime`   — `"audio/mpeg"` or `"audio/wav"`

    **Example queries:**
    - `"Show the trend of monthly online orders this month"`
    - `"Predict monthly income for next year in Tier 1 cities"`
    - `"Compare discount sensitivity between genders"`
    """
    system = _get_system()
    if system is None:
        raise HTTPException(
            status_code=503,
            detail="Intelligent query system is not loaded. Start the server via run_api.py.",
        )
    try:
        result = run_nlp_pipeline(
            query                 = input_data.query,
            system                = system,
            conversation          = _conversation,
            generate_visualization= input_data.generate_visualization,
        )
        return _build_chat_response(result, speak=speak)
    except Exception as exc:
        logger.error("chat/query error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


# ── POST /chat/voice ──────────────────────────────────────────────────────────

@nlp_router.post(
    "/voice",
    response_model=ChatResponse,
    summary="Voice audio upload -> NL response + chart (+ optional voice output)",
)
async def chat_voice_query(
    file: UploadFile = File(..., description="WAV or FLAC audio file."),
    generate_visualization: bool = Query(True),
    speak: bool = Query(
        False,
        description="Set true to receive synthesised audio back. Requires pyttsx3 or gTTS.",
    ),
    language: str = Query("en-US", description="BCP-47 language code for speech recognition."),
    prefer_offline: bool = Query(
        True,
        description=(
            "Try local Sphinx engine before Google Web API. "
            "Requires pocketsphinx + pyaudio. Falls back automatically if unavailable."
        ),
    ),
):
    """
    Voice query endpoint.

    **Step 1 — Speech-to-Text** using `speech_to_text()` from `nlp_voice_io.py`:
    - Engine A: Sphinx (offline) — tried first when `prefer_offline=true`.
      Requires: `pip install pocketsphinx pyaudio`
    - Engine B: Google Web API (online) — automatic fallback.
      Requires: internet connection.
    Both engines use the **SpeechRecognition** Python package.

    **Step 2 — NLP Pipeline** — same as `/chat/query`.

    **Step 3 — Text-to-Speech (optional)** — add `?speak=true` to get
    the response spoken back as audio in `audio_base64`.

    **Required:**
    ```
    pip install SpeechRecognition
    ```
    **Optional (offline STT):**
    ```
    pip install pocketsphinx pyaudio
    ```
    **Optional (TTS output):**
    ```
    pip install pyttsx3    # offline
    pip install gTTS       # online, better quality
    ```
    """
    system = _get_system()
    if system is None:
        raise HTTPException(status_code=503, detail="Intelligent query system is not loaded.")

    # ── Save uploaded audio to temp file ──────────────────────────────────────
    suffix   = os.path.splitext(file.filename or "audio.wav")[-1] or ".wav"
    tmp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # ── Speech-to-Text (SpeechRecognition package via nlp_voice_io) ──────
        # Runs in executor so it does not block the async event loop.
        try:
            query = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: speech_to_text(
                    audio_path     = tmp_path,
                    language       = language,
                    prefer_offline = prefer_offline,
                ),
            )
            logger.info("STT transcription: %r", query)

        except VoiceIOError as stt_err:
            raise HTTPException(
                status_code=422,
                detail=(
                    f"Speech transcription failed: {stt_err}"
                    + (f"  Install: {stt_err.install_hint}" if stt_err.install_hint else "")
                ),
            )

    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    # ── NLP pipeline ──────────────────────────────────────────────────────────
    try:
        result = run_nlp_pipeline(
            query                 = query,
            system                = system,
            conversation          = _conversation,
            generate_visualization= generate_visualization,
        )
        return _build_chat_response(result, speak=speak)

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("chat/voice pipeline error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


# ── POST /chat/speak ──────────────────────────────────────────────────────────

@nlp_router.post(
    "/speak",
    summary="Convert any text to speech — returns audio file or base64 JSON",
)
async def chat_speak(input_data: SpeakInput):
    """
    Standalone Text-to-Speech (TTS) endpoint.

    Synthesise **any** text string to spoken audio.

    You can also trigger TTS automatically from `/chat/query` or
    `/chat/voice` by appending `?speak=true`.

    **Engine options:**
    | engine    | Quality       | Internet | Install              |
    |-----------|---------------|----------|----------------------|
    | `pyttsx3` | Robotic/plain | No       | `pip install pyttsx3` |
    | `gtts`    | Natural/clear | Yes      | `pip install gTTS`   |
    | `auto`    | pyttsx3 first | Maybe    | (whichever is found) |

    **Response modes:**
    - `as_base64=false` (default) → streams the audio file as a download
    - `as_base64=true`  → returns JSON: `{ audio_base64, audio_mime, engine_used }`

    **Python client example:**
    ```python
    import requests, base64

    resp = requests.post(
        "http://localhost:8000/chat/speak",
        json={"text": "The trend is increasing.", "as_base64": True}
    )
    data = resp.json()
    audio_bytes = base64.b64decode(data["audio_base64"])
    open("response.mp3", "wb").write(audio_bytes)
    ```

    **Direct function call (no API needed):**
    ```python
    from nlp.nlp_voice_io import text_to_speech, text_to_speech_base64

    # Save to file
    path = text_to_speech("The average is 22.63 orders per month.")
    print(path)   # /tmp/tts_abc123.wav  or  /tmp/tts_abc123.mp3

    # Get base64 for embedding in a response
    b64, mime = text_to_speech_base64("Hello from the assistant.")
    # Use in HTML: <audio src="data:{mime};base64,{b64}" controls></audio>
    ```
    """
    if not input_data.text.strip():
        raise HTTPException(status_code=422, detail="'text' must not be empty.")

    valid_engines = ("pyttsx3", "gtts", "auto")
    if input_data.engine not in valid_engines:
        raise HTTPException(
            status_code=422,
            detail=f"engine must be one of {valid_engines}, got {input_data.engine!r}.",
        )

    if input_data.as_base64:
        # ── Return base64 JSON ─────────────────────────────────────────────────
        try:
            audio_b64, audio_mime = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: text_to_speech_base64(
                    text     = input_data.text,
                    engine   = input_data.engine,    # type: ignore[arg-type]
                    language = input_data.language,
                    rate     = input_data.rate,
                    volume   = input_data.volume,
                ),
            )
            return SpeakResponse(
                audio_base64 = audio_b64,
                audio_mime   = audio_mime,
                engine_used  = input_data.engine,
            )
        except VoiceIOError as exc:
            raise HTTPException(
                status_code=503,
                detail=f"TTS failed: {exc}"
                       + (f"  Install: {exc.install_hint}" if exc.install_hint else ""),
            )

    else:
        # ── Stream audio file download ─────────────────────────────────────────
        try:
            audio_path = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: text_to_speech(
                    text        = input_data.text,
                    output_path = None,
                    engine      = input_data.engine,  # type: ignore[arg-type]
                    language    = input_data.language,
                    rate        = input_data.rate,
                    volume      = input_data.volume,
                ),
            )
        except VoiceIOError as exc:
            raise HTTPException(
                status_code=503,
                detail=f"TTS failed: {exc}"
                       + (f"  Install: {exc.install_hint}" if exc.install_hint else ""),
            )

        mime     = "audio/mpeg" if audio_path.lower().endswith(".mp3") else "audio/wav"
        filename = "response.mp3" if mime == "audio/mpeg" else "response.wav"
        return FileResponse(
            path       = audio_path,
            media_type = mime,
            filename   = filename,
            headers    = {"X-TTS-Engine": input_data.engine},
        )


# ── GET /chat/history ─────────────────────────────────────────────────────────

@nlp_router.get(
    "/history",
    response_model=HistoryResponse,
    summary="Get full conversation history for this session",
)
async def get_chat_history():
    """
    Returns all turns in the current conversation session —
    queries, intents, entities, and NL responses.
    """
    return HistoryResponse(
        turn_count = _conversation.turn_count,
        summary    = _conversation.get_summary(),
        history    = _conversation.history,
    )


# ── POST /chat/reset ──────────────────────────────────────────────────────────

@nlp_router.post("/reset", summary="Clear conversation session")
async def reset_chat():
    """Clear conversation history and reset the turn counter."""
    _conversation.reset()
    return {"message": "Conversation session reset successfully."}
