#!/usr/bin/env python3
"""
Agent Player - Paikallinen taustapalvelin ja videovirran purkaja
Käyttää yt-dlp -kirjastoa suorien videolinkkien (.m3u8 / .mp4) hakemiseen
sivustoilta kuten xHamster, YouTube, Vimeo, Pornhub, Reddit, Twitter jne.
"""

import http.server
import socketserver
import urllib.parse
import json
import os
import sys
import mimetypes
import traceback

# Varmistetaan UTF-8 tulostus Windows-konsolissa
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

# Tarkistetaan yt-dlp saatavuus
HAS_YTDLP = False
try:
    import yt_dlp
    HAS_YTDLP = True
    print("[INFO] yt-dlp ladattu onnistuneesti.")
except ImportError:
    print("[VAROITUS] yt-dlp ei ole asennettu. Asenna suorittamalla: pip install yt-dlp")

def is_safe_http_url(url):
    """Sallii vain http:// ja https:// -alkuiset URL-osoitteet."""
    if not isinstance(url, str):
        return False
    try:
        parsed = urllib.parse.urlparse(url.strip())
        return parsed.scheme.lower() in ('http', 'https') and bool(parsed.netloc)
    except Exception:
        return False

def is_playlist_url(url):
    u = url.lower()
    return 'list=' in u or '/playlist' in u or '/sets/' in u

def extract_video_info(url):
    """Purkaa suoran videostriimin tai soittolistan tiedot yt-dlp:llä"""
    if not is_safe_http_url(url):
        return {
            "success": False,
            "error": "Virheellinen URL: vain http:// ja https:// -osoitteet sallitaan."
        }

    if not HAS_YTDLP:
        return {
            "success": False,
            "error": "yt-dlp kirjastoa ei ole asennettu palvelimelle."
        }

    # 1. Soittolistan käsittely (esim. YouTube playlist)
    if is_playlist_url(url):
        try:
            ydl_opts_flat = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
                'skip_download': True,
                'socket_timeout': 20,
            }
            with yt_dlp.YoutubeDL(ydl_opts_flat) as ydl:
                info = ydl.extract_info(url, download=False)
                if info and ('entries' in info or info.get('_type') == 'playlist'):
                    raw_entries = info.get('entries') or []
                    items = []
                    for e in raw_entries:
                        if not e:
                            continue
                        vid = e.get('id')
                        v_url = e.get('url') or (f"https://www.youtube.com/watch?v={vid}" if vid else None)
                        if not v_url:
                            continue
                        title = e.get('title') or "Video"
                        dur = e.get('duration') or 0
                        items.append({
                            "url": v_url,
                            "originalUrl": v_url,
                            "title": title,
                            "duration": dur,
                            "type": "youtube" if "youtube" in (e.get('ie_key') or '').lower() or 'youtu' in v_url else "mp4",
                            "sourceId": vid or v_url,
                            "badgeText": "YOUTUBE",
                            "badgeClass": "badge-yt"
                        })
                    return {
                        "success": True,
                        "isPlaylist": True,
                        "playlistTitle": info.get('title') or "Soittolista",
                        "count": len(items),
                        "items": items
                    }
        except Exception as e:
            traceback.print_exc()

    # 2. Yksittäisen videon käsittely
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'format': 'best[ext=mp4]/best',
        'noplaylist': True,
        'socket_timeout': 10,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            if not info:
                return {"success": False, "error": "Videotietoja ei löytynyt."}

            # Etsitään paras striimi-URL
            stream_url = info.get('url')
            title = info.get('title') or "Video"
            duration = info.get('duration') or 0
            thumbnail = info.get('thumbnail') or ""
            extractor = info.get('extractor', '').lower()

            # Tarkistetaan onko kyseessä HLS (.m3u8)
            is_hls = (
                '.m3u8' in stream_url.lower() or 
                info.get('protocol') in ('m3u8', 'm3u8_native') or
                info.get('ext') == 'm3u8'
            )

            video_type = 'hls' if is_hls else 'mp4'

            return {
                "success": True,
                "originalUrl": url,
                "streamUrl": stream_url,
                "title": title,
                "duration": duration,
                "thumbnail": thumbnail,
                "type": video_type,
                "extractor": extractor
            }
    except Exception as e:
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e)
        }

ALLOWED_ORIGINS = {
    f"http://localhost:{PORT}",
    f"http://127.0.0.1:{PORT}",
}

class AgentPlayerHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        # Sallitaan CORS vain omalta localhost-osoitteelta
        origin = self.headers.get('Origin', '')
        if origin in ALLOWED_ORIGINS:
            self.send_header('Access-Control-Allow-Origin', origin)
            self.send_header('Vary', 'Origin')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Referrer-Policy', 'strict-origin-when-cross-origin')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        # API: Videon purku GET-parametrilla /api/resolve?url=...
        if parsed.path == '/api/resolve':
            query = urllib.parse.parse_qs(parsed.query)
            url = query.get('url', [None])[0]
            if not url:
                self.send_json_response({"success": False, "error": "URL puuttuu."}, status=400)
                return
            if not is_safe_http_url(url):
                self.send_json_response({"success": False, "error": "Vain http:// ja https:// -osoitteet sallitaan."}, status=400)
                return

            result = extract_video_info(url)
            self.send_json_response(result)
            return

        # API: Palvelimen tilatarkistus /api/status
        if parsed.path == '/api/status':
            self.send_json_response({
                "status": "online",
                "ytdlp": HAS_YTDLP,
                "port": PORT
            })
            return

        # Estetään palvelinskriptien ja piilotiedostojen lukeminen selaimella
        clean_path = urllib.parse.unquote(parsed.path).lstrip('/')
        if (
            clean_path.startswith('.')
            or '/.' in clean_path
            or clean_path.startswith('__pycache__')
            or clean_path.lower().endswith(('.py', '.pyc', '.bat'))
        ):
            self.send_response(403)
            self.end_headers()
            return

        # Staattiset tiedostot (index.html, styles.css, app.js...)
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)

        # API: Videon purku POST-pyynnöllä /api/resolve
        if parsed.path == '/api/resolve':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            try:
                data = json.loads(body)
                url = data.get('url')
                if not url:
                    self.send_json_response({"success": False, "error": "URL puuttuu."}, status=400)
                    return
                if not is_safe_http_url(url):
                    self.send_json_response({"success": False, "error": "Vain http:// ja https:// -osoitteet sallitaan."}, status=400)
                    return
                result = extract_video_info(url)
                self.send_json_response(result)
            except Exception as e:
                self.send_json_response({"success": False, "error": "Virheellinen JSON: " + str(e)}, status=400)
            return

        self.send_response(404)
        self.end_headers()

    def send_json_response(self, data, status=200):
        body = json.dumps(data).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def run():
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), AgentPlayerHandler) as httpd:
        print("=" * 60)
        print(f"[AGENT PLAYER] Palvelin kaynnissa osoitteessa:")
        print(f"   http://localhost:{PORT}")
        print("=" * 60)
        print("Paina Ctrl+C pysayttaaksesi palvelimen.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nPalvelin sammutettu.")

if __name__ == '__main__':
    run()
