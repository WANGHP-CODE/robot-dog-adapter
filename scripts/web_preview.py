"""HTTP MJPEG streaming preview for Hikvision camera.

Open browser at http://localhost:8080 to view the live stream.
"""

import argparse
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import cv2
from flask import Flask, Response, render_template_string

from src.rtsp_client import RTSPClient
from src.utils.logger import get_logger

logger = get_logger(__name__)

app = Flask(__name__)

# Global stream source; set by main()
_stream_url: str = ""
_stream_name: str = "camera"


HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ name }} - Live Preview</title>
    <style>
        body { margin: 0; background: #111; color: #fff; font-family: sans-serif; text-align: center; }
        h1 { margin: 10px 0; font-size: 18px; }
        img { max-width: 95vw; max-height: 90vh; border: 1px solid #333; }
        .info { color: #aaa; font-size: 14px; margin-top: 8px; }
    </style>
</head>
<body>
    <h1>{{ name }} - RTSP Live Preview</h1>
    <img src="/video_feed" alt="live stream">
    <div class="info">URL: {{ url }}</div>
</body>
</html>
"""


def generate_frames():
    """Yield MJPEG frames from RTSP stream."""
    client = RTSPClient(url=_stream_url, name=_stream_name, reconnect=True)
    try:
        for frame in client.stream():
            ret, buffer = cv2.imencode(".jpg", frame)
            if not ret:
                continue
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
            )
    finally:
        client.disconnect()


@app.route("/")
def index():
    return render_template_string(HTML_PAGE, name=_stream_name, url=_stream_url)


@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Web preview for Hikvision RTSP stream")
    parser.add_argument("--ip", default="192.168.110.220", help="Camera IP")
    parser.add_argument("--username", default="admin", help="Username")
    parser.add_argument("--password", default="3edc$RFV", help="Password")
    parser.add_argument(
        "--channel", "-c", type=int, choices=[101, 102, 201, 202], default=101
    )
    parser.add_argument("--port", "-p", type=int, default=8080, help="HTTP server port")
    parser.add_argument(
        "--host", default="0.0.0.0", help="HTTP server host (0.0.0.0 allows remote access)"
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    global _stream_url, _stream_name
    _stream_url = f"rtsp://{args.username}:{args.password}@{args.ip}:554/Streaming/Channels/{args.channel}"
    _stream_name = {
        101: "hikvision_visible_main",
        102: "hikvision_visible_sub",
        201: "hikvision_thermal_main",
        202: "hikvision_thermal_sub",
    }[args.channel]

    logger.info(f"Starting web preview for {_stream_name}")
    logger.info(f"RTSP: {_stream_url}")
    logger.info(f"Open browser: http://localhost:{args.port}")

    # Flask reloader spawns a second process and breaks VideoCapture,
    # so disable it explicitly.
    app.run(host=args.host, port=args.port, debug=False, use_reloader=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
