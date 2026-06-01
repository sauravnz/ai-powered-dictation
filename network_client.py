import requests
import time
from config import load_config

class NetworkClient:
    def __init__(self):
        self.config = load_config()
        self.server_url = self.config.get("server_url", "http://192.168.1.100:8000")
        self.timeout = self.config.get("timeout_seconds", 30)
        self.max_retries = self.config.get("max_retries", 3)
        
    def check_health(self) -> bool:
        try:
            response = requests.get(f"{self.server_url}/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
            
    def process_dictation(self, audio_file_path: str) -> str:
        """
        End-to-end process: transcribe then refine.
        Returns the final refined text.
        """
        # 1. Transcribe
        raw_text = self._transcribe(audio_file_path)
        if not raw_text:
            return ""
            
        # 2. Refine
        refined_text = self._refine(raw_text)
        
        # Fallback to raw text if refinement fails but we have transcription
        return refined_text if refined_text else raw_text
        
    def _transcribe(self, audio_file_path: str) -> str:
        url = f"{self.server_url}/transcribe"
        
        for attempt in range(self.max_retries):
            try:
                with open(audio_file_path, 'rb') as f:
                    files = {'audio': (audio_file_path.split('/')[-1], f, 'audio/wav')}
                    response = requests.post(url, files=files, timeout=self.timeout)
                    
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        return data.get("text", "")
                
                print(f"Transcription attempt {attempt+1} failed: {response.status_code}")
                
            except Exception as e:
                print(f"Transcription error on attempt {attempt+1}: {e}")
                
            if attempt < self.max_retries - 1:
                time.sleep(2 ** attempt) # Exponential backoff
                
        return ""
        
    def _refine(self, text: str) -> str:
        url = f"{self.server_url}/refine"
        
        try:
            payload = {"text": text}
            response = requests.post(url, json=payload, timeout=self.timeout)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    return data.get("text", "")
                    
        except Exception as e:
            print(f"Refinement error: {e}")
            
        return ""
