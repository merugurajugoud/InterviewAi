import os
import asyncio
import google.generativeai as genai
from dotenv import load_dotenv

_here = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_here, '..', '.env'))
load_dotenv(os.path.join(_here, '..', '..', '.env'))

GENAI_API_KEY = os.getenv("GEMINI_API_KEY")
if GENAI_API_KEY:
    genai.configure(api_key=GENAI_API_KEY)

# Model fallback order — try cheapest/highest-quota first
_MODELS = ["gemini-1.5-flash-8b", "gemini-1.5-flash", "gemini-2.0-flash"]


def _try_generate(model_name: str, prompt) -> str:
    model = genai.GenerativeModel(model_name)
    if isinstance(prompt, list):
        return model.generate_content(prompt).text
    return model.generate_content(prompt).text


def _generate_with_fallback(prompt) -> str:
    last_err = None
    for model_name in _MODELS:
        try:
            return _try_generate(model_name, prompt)
        except Exception as e:
            last_err = e
            err_str = str(e)
            # Only fall through on quota/rate errors
            if "429" in err_str or "quota" in err_str.lower() or "rate" in err_str.lower():
                continue
            raise
    raise last_err


def transcribe_audio(file_path: str) -> str:
    """Uploads an audio file to Gemini and transcribes it."""
    if not GENAI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")

    audio_file = genai.upload_file(path=file_path)
    try:
        prompt = "Please transcribe the following audio file. Only return the transcription text and nothing else."
        return _generate_with_fallback([prompt, audio_file])
    finally:
        try:
            genai.delete_file(audio_file.name)
        except Exception:
            pass


def ask_assistant(prompt: str, context: str = "") -> str:
    """Sends a chat prompt to the Gemini API with model fallback."""
    if not GENAI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")

    full_prompt = prompt
    if context:
        full_prompt = f"Context:\n{context}\n\nUser Query: {prompt}"

    return _generate_with_fallback(full_prompt)
