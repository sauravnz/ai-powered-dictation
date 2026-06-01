# Voice Dictation Client (macOS)

This is the frontend component for the local privacy-first voice dictation system.
It runs on a MacBook Pro, listens for a global hotkey, records audio, sends it to the Mac Mini server, and injects the refined text into the active application.

## Prerequisites

1. macOS Sonoma or later
2. Python 3.11+
3. Mac Mini server must be running and accessible on the local network

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: `pyaudio` might require portaudio to be installed via Homebrew first: `brew install portaudio`*

2. Run the application:
   ```bash
   python main.py
   ```

3. Permissions:
   On first run, macOS will prompt you for:
   - **Microphone Access**: Required to record your voice
   - **Accessibility Access**: Required to listen for global hotkeys and inject text into other applications
   
   *You must grant these permissions in System Settings > Privacy & Security.*

## Usage

1. Click on any text field in any application (Mail, Slack, VS Code, etc.)
2. Press and hold `Cmd+Shift+V`
3. Speak naturally
4. Release `Cmd+Shift+V`
5. Wait a few seconds for the refined text to be automatically injected!

## Configuration

The app creates a configuration file at `~/.dictation_config.json`. You can edit this file to change the server URL or hotkey:

```json
{
    "server_url": "http://192.168.1.100:8000",
    "hotkey": "<cmd>+<shift>+v",
    "model": "phi3",
    "timeout_seconds": 30,
    "max_retries": 3,
    "max_recording_duration": 60
}
```

Restart the app after changing the configuration.
