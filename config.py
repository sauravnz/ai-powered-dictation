import os
import json
from pathlib import Path

CONFIG_FILE = os.path.expanduser("~/.dictation_config.json")

DEFAULT_CONFIG = {
    "server_url": "http://192.168.1.100:8000",
    "hotkey": "<cmd>+<shift>+v",
    "model": "phi3",
    "timeout_seconds": 30,
    "max_retries": 3,
    "max_recording_duration": 60
}

def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG
        
    try:
        with open(CONFIG_FILE, 'r') as f:
            config = json.load(f)
            # Merge with defaults to ensure all keys exist
            merged = DEFAULT_CONFIG.copy()
            merged.update(config)
            return merged
    except Exception as e:
        print(f"Error loading config: {e}")
        return DEFAULT_CONFIG

def save_config(config):
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=4)
        # Ensure only user can read it
        os.chmod(CONFIG_FILE, 0o600)
    except Exception as e:
        print(f"Error saving config: {e}")
