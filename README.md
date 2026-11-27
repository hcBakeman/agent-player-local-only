# Agent Player (Local Only)

**Agent Player** is a seamless, desktop-oriented web video player and playlist manager that runs locally on your machine. Play YouTube videos, full YouTube playlists, Vimeo links, and direct video files / HLS streams continuously with **persistent Full Screen** mode across track changes.

---

## 🌟 Key Features

1. **Continuous Autoplay & Playlist Queue**:
   - Sequential playback with automatic advancement to the next track when a video ends.
   - Optional **Loop** mode to repeat the playlist continuously.

2. **Persistent Fullscreen Experience**:
   - Fullscreen is maintained on the master player container (`#player-container`).
   - Seamlessly switches from YouTube to MP4 or Vimeo without exiting fullscreen.
   - Smooth auto-hiding HUD (controls and progress bar fade out when mouse is inactive).

3. **Local Backend (`server.py`) with `yt-dlp`**:
   - **Full YouTube Playlist Support**: Paste any YouTube playlist URL (e.g. `https://www.youtube.com/playlist?list=...`) and all songs are extracted and added to the queue in seconds.
   - **Direct Video Stream Resolution**: Extracts streams from 1800+ sites.
   - **Local CORS Handling**: Avoids browser cross-origin blocks.

4. **Multi-Source Support**:
   - 🔴 **YouTube**: Individual videos, Shorts, embed links, and full playlists.
   - 🔵 **Vimeo**: Direct links and embed formats.
   - 🟢 **Direct Video Files**: `.mp4`, `.webm`, `.mov`, `.ogg`.
   - 🟣 **HLS Streams**: `.m3u8` live and adaptive streams.

5. **Volume Control & Shortcuts**:
   - HUD speaker button with hover volume slider.
   - Volume adjustment via keyboard arrow keys (`↑` / `↓` in 5% increments) and mute toggle (`M`).
   - On-screen volume HUD indicator toast.
   - Persistent volume level and mute state in `localStorage`.

---

## 🚀 Quick Start

### Windows:
Double-click **`start.bat`**. This will:
1. Start the local Python backend server (`server.py`).
2. Automatically open your default web browser to: **http://localhost:8080**

### Terminal / Command Line:
```bash
python server.py
```
Then open your browser to **http://localhost:8080**.

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|---|---|
| **Space** | Play / Pause |
| **F** | Toggle Full Screen |
| **N** | Next Video |
| **P** | Previous Video |
| **↑ (Up Arrow)** | Volume Up (+5%) |
| **↓ (Down Arrow)** | Volume Down (-5%) |
| **M** | Mute / Unmute |

---

## 📋 Requirements
- Python 3.8+
- `yt-dlp` (`pip install yt-dlp`)
- Modern web browser (Chrome, Edge, Firefox, Brave)
