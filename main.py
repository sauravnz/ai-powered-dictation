import threading
import time
import os
import rumps
from pynput import keyboard

from audio_recorder import AudioRecorder
from network_client import NetworkClient
from accessibility_injector import inject_text
from config import load_config

class VoiceDictationApp(rumps.App):
    def __init__(self):
        super(VoiceDictationApp, self).__init__("🎙️ Ready")
        self.config = load_config()
        self.recorder = AudioRecorder()
        self.network = NetworkClient()
        
        self.is_recording = False
        self.processing = False
        
        # Parse hotkey from config
        # pynput format: '<cmd>+<shift>+v'
        self.hotkey_str = self.config.get("hotkey", "<cmd>+<shift>+v")
        
        self.setup_hotkey()
        
    def setup_hotkey(self):
        # We use GlobalHotKeys from pynput
        self.hotkey_listener = keyboard.GlobalHotKeys({
            self.hotkey_str: self.on_hotkey_press
        })
        self.hotkey_listener.start()
        
        # We also need to know when keys are released to stop recording
        # This is a bit tricky with GlobalHotKeys, so we'll use a regular listener too
        # just for the release event of the main key (e.g., 'v')
        self.key_listener = keyboard.Listener(on_release=self.on_key_release)
        self.key_listener.start()
        
    def on_hotkey_press(self):
        if not self.is_recording and not self.processing:
            self.start_dictation()
            
    def on_key_release(self, key):
        if self.is_recording:
            # Check if it's the 'v' key (or whatever the main key is)
            # In a real app, we'd parse the hotkey string properly
            try:
                if hasattr(key, 'char') and key.char == 'v':
                    self.stop_dictation()
            except AttributeError:
                pass
                
    def start_dictation(self):
        self.is_recording = True
        self.title = "🔴 Recording"
        
        # Optional: play a system beep
        os.system("afplay /System/Library/Sounds/Tink.aiff &")
        
        self.recorder.start_recording()
        
    def stop_dictation(self):
        if not self.is_recording:
            return
            
        self.is_recording = False
        self.title = "⏳ Processing"
        self.processing = True
        
        # Stop recording and get file path
        audio_file = self.recorder.stop_recording()
        
        if not audio_file:
            self.title = "🎙️ Ready"
            self.processing = False
            return
            
        # Process in a background thread so UI doesn't freeze
        threading.Thread(target=self.process_audio, args=(audio_file,)).start()
        
    def process_audio(self, audio_file):
        try:
            # Send to server for transcription and refinement
            final_text = self.network.process_dictation(audio_file)
            
            if final_text:
                # Inject text
                success = inject_text(final_text)
                if success:
                    rumps.notification("Voice Dictation", "Success", "Text injected successfully")
                else:
                    rumps.notification("Voice Dictation", "Warning", "Text copied to clipboard")
            else:
                rumps.notification("Voice Dictation", "Error", "Failed to process dictation")
                
        except Exception as e:
            print(f"Error processing dictation: {e}")
            rumps.notification("Voice Dictation", "Error", str(e))
        finally:
            # Cleanup
            if os.path.exists(audio_file):
                os.remove(audio_file)
                
            self.title = "🎙️ Ready"
            self.processing = False

    @rumps.clicked("Preferences...")
    def prefs(self, _):
        rumps.alert("Preferences", f"Server URL: {self.config.get('server_url')}\nHotkey: {self.hotkey_str}\n\nTo change, edit ~/.dictation_config.json")
        
    @rumps.clicked("Test Connection")
    def test_conn(self, _):
        is_up = self.network.check_health()
        if is_up:
            rumps.alert("Connection Test", "Server is online and reachable!")
        else:
            rumps.alert("Connection Test", f"Cannot reach server at {self.network.server_url}")

if __name__ == "__main__":
    app = VoiceDictationApp()
    app.run()
