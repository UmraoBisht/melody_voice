# Agent Chime

Plays a celebratory chime sound (LG washer melody) when an Antigravity agent finishes a task.

## How it works

The `.agents/hooks.json` hook triggers `play_chime.bat` on the agent `Stop` event, which runs `play_chime.py` to play the `lg_washer.mp3` sound file.

## Configuration

Edit `.agents/play_chime.py` to change:
- `MELODY` - select a different melody style
- `VOLUME` - adjust playback volume (0-100)
- `ENABLE_SPEECH` - toggle Windows TTS announcement
- `ENABLE_NIGHT_MODE` - auto-reduce volume at night
