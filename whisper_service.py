import subprocess
import os
import json
import logging

logger = logging.getLogger(__name__)

# Path to whisper.cpp main executable
WHISPER_BIN = os.environ.get("WHISPER_BIN", "./whisper.cpp/main")
# Path to model
WHISPER_MODEL = os.environ.get("WHISPER_MODEL", "./whisper.cpp/models/ggml-small.en.bin")

def transcribe_audio(audio_path: str) -> dict:
    """
    Transcribe audio using whisper.cpp.
    Returns a dictionary with the transcribed text.
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
    # Build command for whisper.cpp
    # -m: model path
    # -f: file path
    # -oj: output JSON
    # -nt: no timestamps in text output
    # -np: no progress
    cmd = [
        WHISPER_BIN,
        "-m", WHISPER_MODEL,
        "-f", audio_path,
        "-oj",
        "-nt",
        "-np"
    ]
    
    try:
        # Note: In a real deployment, whisper.cpp with -oj creates a .json file next to the audio
        # or we can parse stdout if it outputs JSON directly.
        # For simplicity in this wrapper, we assume we capture stdout and it contains the text,
        # or we read the generated JSON file.
        
        # Check if binaries exist, if not return mock data for development
        if not os.path.exists(WHISPER_BIN) or not os.path.exists(WHISPER_MODEL):
            logger.warning("Whisper binaries not found. Returning mock transcription.")
            return {
                "text": "This is a mock transcription because whisper.cpp is not installed.",
                "confidence": 0.99
            }
            
        process = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        # Look for the JSON output file
        json_path = f"{audio_path}.json"
        if os.path.exists(json_path):
            with open(json_path, 'r') as f:
                data = json.load(f)
                
            # Extract text from whisper.cpp JSON output format
            text = ""
            if "transcription" in data:
                for segment in data["transcription"]:
                    if "text" in segment:
                        text += segment["text"] + " "
            
            return {
                "text": text.strip(),
                "confidence": 0.95 # Mock confidence as whisper.cpp doesn't always provide it easily
            }
        else:
            # Fallback to parsing stdout if JSON file wasn't created
            return {
                "text": process.stdout.strip(),
                "confidence": 0.90
            }
            
    except subprocess.CalledProcessError as e:
        logger.error(f"Whisper transcription failed: {e.stderr}")
        raise Exception(f"Transcription failed: {e.stderr}")
    except Exception as e:
        logger.error(f"Error in whisper service: {str(e)}")
        raise
