import subprocess
import time
import os

def inject_text(text: str) -> bool:
    """
    Inject text into the active application.
    For the Python implementation, we'll use AppleScript via osascript
    to copy the text to clipboard and simulate Cmd+V.
    This is more reliable than raw PyObjC for cross-app compatibility in a script.
    """
    if not text:
        return False
        
    try:
        # First, put text on clipboard using pbcopy
        process = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
        process.communicate(text.encode('utf-8'))
        
        # Small delay to ensure clipboard is updated
        time.sleep(0.1)
        
        # Then simulate Cmd+V using AppleScript
        applescript = """
        tell application "System Events"
            keystroke "v" using command down
        end tell
        """
        
        result = subprocess.run(['osascript', '-e', applescript], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("Text injected successfully")
            return True
        else:
            print(f"Failed to inject text: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"Error injecting text: {e}")
        return False
