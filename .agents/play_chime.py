import winsound
import time
import sys
import json
import os
import ctypes
import datetime
import subprocess

# ==============================================================================
# CONFIGURATION
# ==============================================================================
# Select your preferred laundry finished melody here:
# Options: "lg_washer", "laundry", "samsung", "lg", "simple"
MELODY = "lg_washer"
# Volume percentage for MP3 playback (0 to 100)
VOLUME = 60
# Enable speaking voice notification via Windows TTS (True/False)
ENABLE_SPEECH = False
# Enable printing a celebratory ASCII washing machine (True/False)
ENABLE_ASCII_ART = True
# Enable Night Mode (reduces volume to 15% between 10 PM and 7 AM)
ENABLE_NIGHT_MODE = True
# ==============================================================================

ASCII_WASHING_MACHINE = r"""
     .--------------.
    /  (  O  O  O  ) \
   |==================|
   |   .----------.   |
   |  /   ____     \  |
   | |   /    \     | |
   | |  |  O   |    | |
   | |   \____/     | |
   |  \            /  |
   |   '----------'   |
   |   LG WASHER MP3  |
   '------------------'
"""

MELODIES = {
    "laundry": [
        # A happy, rising wash-cycle completed arpeggio
        (659, 120),  # E5
        (784, 120),  # G5
        (1318, 120), # E6
        (1047, 120), # C6
        (1175, 120), # D6
        (1568, 250), # G6
    ],
    "samsung": [
        # A cute, cheerful Samsung style cycle-complete melody
        (523, 100),  # C5
        (659, 100),  # E5
        (784, 100),  # G5
        (1047, 150), # C6
        (0, 50),     # Pause
        (784, 100),  # G5
        (1047, 250), # C6
        (0, 100),    # Pause
        (1318, 150), # E6
        (1175, 150), # D6
        (1047, 300), # C6
    ],
    "lg": [
        # A fast, electronic LG style tune
        (784, 80),   # G5
        (988, 80),   # B5
        (1175, 80),  # D6
        (1568, 150), # G6
        (0, 30),     # Pause
        (1175, 80),  # D6
        (1568, 250), # G6
    ],
    "simple": [
        # Simple, professional double-beep
        (880, 150),  # A5
        (0, 50),     # Pause
        (880, 150),  # A5
    ]
}

def speak_text(text):
    if not ENABLE_SPEECH:
        return
    ps_cmd = f"Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')"
    try:
        # Spawn powershell speech synthesis asynchronously in background
        subprocess.Popen(["powershell", "-Command", ps_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        sys.stderr.write(f"TTS Speech error: {e}\n")
        sys.stderr.flush()

def get_adjusted_volume(base_volume):
    if ENABLE_NIGHT_MODE:
        now = datetime.datetime.now()
        if now.hour >= 22 or now.hour < 7:
            sys.stderr.write("Night mode active! Lowering volume to 15%.\n")
            sys.stderr.flush()
            return 15
    return base_volume

def play_mp3(file_path, volume_pct=100):
    winmm = ctypes.windll.winmm
    cmd = f'open "{file_path}" type mpegvideo alias mp3'
    ret = winmm.mciSendStringW(cmd, None, 0, None)
    if ret != 0:
        cmd = f'open "{file_path}" alias mp3'
        ret = winmm.mciSendStringW(cmd, None, 0, None)
    if ret != 0:
        return False
    
    # MCI volume range is 0 to 1000. Scale volume_pct (0-100) to 0-1000.
    mci_volume = max(0, min(1000, int(volume_pct * 10)))
    winmm.mciSendStringW(f"setaudio mp3 volume to {mci_volume}", None, 0, None)
    
    ret = winmm.mciSendStringW("play mp3 wait", None, 0, None)
    winmm.mciSendStringW("close mp3", None, 0, None)
    return ret == 0

def play_melody(name):
    if ENABLE_ASCII_ART:
        sys.stderr.write(ASCII_WASHING_MACHINE + "\n")
        sys.stderr.flush()
        
    if name == "lg_washer":
        script_dir = os.path.dirname(os.path.abspath(__file__))
        workspace_root = os.path.dirname(script_dir)
        paths_to_check = [
            os.path.join(script_dir, "lg_washer.mp3"),
            os.path.join(workspace_root, "lg_washer.mp3"),
            os.path.abspath("lg_washer.mp3"),
        ]
        
        mp3_path = None
        for path in paths_to_check:
            if os.path.exists(path):
                mp3_path = path
                break
                
        if mp3_path:
            try:
                target_volume = get_adjusted_volume(VOLUME)
                sys.stderr.write(f"Playing MP3 chime from {mp3_path} at {target_volume}% volume...\n")
                sys.stderr.flush()
                
                # Speak congratulations
                speak_text("Task completed successfully!")
                
                if play_mp3(mp3_path, target_volume):
                    return
            except Exception as e:
                sys.stderr.write(f"Error playing MP3 chime: {e}\n")
                sys.stderr.flush()
        
        # Fallback if MP3 is not found or fails to play
        sys.stderr.write("Falling back to LG beep melody.\n")
        sys.stderr.flush()
        name = "lg"

    # Speak if we had to fall back to beep
    speak_text("Task completed!")

    notes = MELODIES.get(name, MELODIES["laundry"])
    for freq, duration in notes:
        try:
            if freq == 0:
                time.sleep(duration / 1000.0)
            else:
                winsound.Beep(freq, duration)
                # Short silent window between notes for clear articulation
                time.sleep(0.02)
        except Exception as e:
            sys.stderr.write(f"Error playing beep: {e}\n")
            sys.stderr.flush()

def main():
    # Play the chime melody
    play_melody(MELODY)
    
    # Antigravity hooks contract: output valid JSON to stdout
    # stderr can be used for any diagnostic output
    sys.stdout.write(json.dumps({"decision": "allow"}))
    sys.stdout.flush()

if __name__ == "__main__":
    main()
