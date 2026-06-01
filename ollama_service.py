import requests
import json
import logging

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "phi3"

SYSTEM_PROMPT = """You are a transcription refinement assistant. You receive raw speech-to-text output and refine it into clear, grammatically correct text. 

Rules:
1. Remove filler words: um, uh, like, you know, right, basically, honestly, actually
2. Fix grammar: subject-verb agreement, tense, articles (a/the)
3. Add punctuation: periods, commas, apostrophes, question marks
4. Preserve tone and intent
5. Keep the response the same length or shorter
6. Do NOT add information not present in the original text
7. Return ONLY the refined text, no explanations

Raw transcription: {user_input}"""

def refine_text(text: str, model: str = DEFAULT_MODEL) -> str:
    """
    Send raw text to Ollama for refinement.
    """
    prompt = SYSTEM_PROMPT.format(user_input=text)
    
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9
        }
    }
    
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return data.get("response", "").strip()
        else:
            logger.warning(f"Ollama returned status code {response.status_code}. Returning original text.")
            # If Ollama is not running or returns an error, fallback to returning the original text
            return text
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to connect to Ollama: {str(e)}")
        # If connection fails, fallback to original text
        return text
