import pyaudio
import wave
import threading
import time
import os

class AudioRecorder:
    def __init__(self):
        self.chunk = 1024
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000 # Optimal for whisper
        self.p = pyaudio.PyAudio()
        self.frames = []
        self.is_recording = False
        self.stream = None
        self.output_filename = ""
        
    def start_recording(self):
        if self.is_recording:
            return
            
        self.frames = []
        self.is_recording = True
        self.output_filename = f"/tmp/dictation_{int(time.time())}.wav"
        
        self.stream = self.p.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )
        
        # Start a thread to read audio data
        self.record_thread = threading.Thread(target=self._record_loop)
        self.record_thread.start()
        print("Recording started...")
        
    def _record_loop(self):
        while self.is_recording:
            try:
                data = self.stream.read(self.chunk, exception_on_overflow=False)
                self.frames.append(data)
            except Exception as e:
                print(f"Error reading audio stream: {e}")
                break
                
    def stop_recording(self) -> str:
        if not self.is_recording:
            return ""
            
        self.is_recording = False
        if hasattr(self, 'record_thread'):
            self.record_thread.join()
            
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            
        print("Recording stopped. Saving file...")
        
        # Save to wav file
        wf = wave.open(self.output_filename, 'wb')
        wf.setnchannels(self.channels)
        wf.setsampwidth(self.p.get_sample_size(self.format))
        wf.setframerate(self.rate)
        wf.writeframes(b''.join(self.frames))
        wf.close()
        
        return self.output_filename
        
    def cleanup(self):
        self.p.terminate()
        if os.path.exists(self.output_filename):
            try:
                os.remove(self.output_filename)
            except:
                pass
