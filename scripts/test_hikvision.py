"""Quick test for Hikvision dual-light camera RTSP stream.

Default channel mapping for Hikvision dual-light cameras:
- 101: visible light main stream (1920x1080)
- 102: visible light sub stream (704x576)
- 201: thermal imaging main stream (1280x720)
- 202: thermal imaging sub stream (320x240)
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.video_tester import main


def build_rtsp_url(ip: str, username: str, password: str, channel: int) -> str:
    """Build Hikvision RTSP URL."""
    return f"rtsp://{username}:{password}@{ip}:554/Streaming/Channels/{channel}"


def main_hikvision(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Test Hikvision camera RTSP stream")
    parser.add_argument("--ip", default="192.168.110.220", help="Camera IP address")
    parser.add_argument("--username", default="admin", help="Login username")
    parser.add_argument("--password", default="3edc$RFV", help="Login password")
    parser.add_argument(
        "--channel",
        "-c",
        type=int,
        choices=[101, 102, 201, 202],
        default=101,
        help="Stream channel: 101/102=visible, 201/202=thermal",
    )
    parser.add_argument("--show", action="store_true", help="Display video window")
    parser.add_argument("--max-frames", "-m", type=int, default=100, help="Stop after N frames")
    parser.add_argument("--save-frames", action="store_true", help="Save sample frames")
    args = parser.parse_args(argv)

    url = build_rtsp_url(args.ip, args.username, args.password, args.channel)
    channel_name = {
        101: "visible_main",
        102: "visible_sub",
        201: "thermal_main",
        202: "thermal_sub",
    }[args.channel]

    argv = [
        "--url", url,
        "--name", f"hikvision_{channel_name}",
        "--max-frames", str(args.max_frames),
    ]
    if args.show:
        argv.append("--show")
    if args.save_frames:
        argv.append("--save-frames")

    return main(argv)


if __name__ == "__main__":
    sys.exit(main_hikvision())
