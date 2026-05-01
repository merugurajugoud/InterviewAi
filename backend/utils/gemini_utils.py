import os
from dotenv import load_dotenv

_here = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_here, '..', '.env'))
load_dotenv(os.path.join(_here, '..', '..', '.env'))

GENAI_API_KEY = os.getenv("GEMINI_API_KEY")

_MODELS = ["gemini-2.0-flash-lite", "gemini-2.0-flash", "gemini-2.5-flash"]


def _generate(prompt) -> str:
    from google import genai
    import time
    client = genai.Client(api_key=GENAI_API_KEY)
    last_err = None
    for model in _MODELS:
        for attempt in range(4):  # up to 4 attempts per model
            try:
                response = client.models.generate_content(model=model, contents=prompt)
                return response.text
            except Exception as e:
                last_err = e
                err = str(e)
                if "429" in err or "503" in err or "quota" in err.lower() or "rate" in err.lower() or "unavailable" in err.lower():
                    wait = [2, 5, 10, 20][attempt]
                    time.sleep(wait)
                    continue
                raise
    raise last_err


def transcribe_audio(file_path: str) -> str:
    if not GENAI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found.")
    from google import genai
    from google.genai import types

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    # Check size — inline limit is 20MB
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > 19:
        raise ValueError(f"Audio file too large ({size_mb:.1f}MB). Please keep it under 19MB.")

    ext = os.path.splitext(file_path)[1].lower().lstrip(".")
    mime_map = {"mp3": "audio/mpeg", "wav": "audio/wav", "m4a": "audio/mp4", "ogg": "audio/ogg"}
    mime = mime_map.get(ext, "audio/wav")

    client = genai.Client(api_key=GENAI_API_KEY)
    last_err = None
    for model in _MODELS:
        for attempt in range(4):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[
                        types.Content(parts=[
                            types.Part(text="Please transcribe the following audio. Only return the transcription text, nothing else."),
                            types.Part(inline_data=types.Blob(mime_type=mime, data=file_bytes)),
                        ])
                    ]
                )
                return response.text
            except Exception as e:
                last_err = e
                err = str(e)
                if "429" in err or "503" in err or "quota" in err.lower() or "rate" in err.lower() or "unavailable" in err.lower():
                    wait = [2, 5, 10, 20][attempt]
                    import time
                    time.sleep(wait)
                    continue
                raise
    raise last_err


def ask_assistant(prompt: str, context: str = "") -> str:
    if not GENAI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found.")
    full_prompt = f"Context:\n{context}\n\nUser Query: {prompt}" if context else prompt
    return _generate(full_prompt)
