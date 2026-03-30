import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure the Gemini API key
GENAI_API_KEY = os.getenv("GEMINI_API_KEY")
if GENAI_API_KEY:
    genai.configure(api_key=GENAI_API_KEY)

def transcribe_audio(file_path: str) -> str:
    """Uploads an audio file to Gemini and asks it to transcribe the audio."""
    if not GENAI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")
    
    # Upload the file to the Gemini File API
    audio_file = genai.upload_file(path=file_path)
    
    try:
        # Use Gemini 1.5 Pro or Flash to generate content
        # Flash is usually fast enough for transcription
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = "Please transcribe the following audio file. Only return the transcription text and nothing else."
        
        response = model.generate_content([prompt, audio_file])
        return response.text
    finally:
        # Clean up the file from Google's servers
        try:
            genai.delete_file(audio_file.name)
        except Exception:
            pass

def ask_assistant(prompt: str, context: str = "") -> str:
    """Sends a chat prompt to the Gemini API."""
    if not GENAI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")
        
    model = genai.GenerativeModel("gemini-1.5-flash")
    
    full_prompt = prompt
    if context:
        full_prompt = f"Context Context Context:\\n{context}\\n\\nUser Query: {prompt}"
        
    response = model.generate_content(full_prompt)
    return response.text
