"""RTSP video stream test utility."""

from __future__ import annotations

import argparse
import os
import signal
import sys
import time
from pathlib import Path

import cv2

from src.rtsp_client import RTSPClient, save_frame
from src.utils.logger import get_logger

logger = get_logger(__name__)


class VideoTester:
    """Test tool for robot dog RTSP video streams."""

    def __init__(
        self,
        url: str,
        name: str = "camera",
        show: bool = False,
        save_frames: bool = False,
        output_dir: str = "captures",
        max_frames: int | None = None,
        reconnect: bool = True,
    ) -> None:
        self.client = RTSPClient(url=url, name=name, reconnect=reconnect)
        self.show = show
        self.save_frames = save_frames
        self.output_dir = output_dir
        self.max_frames = max_frames
        self._running = False

    def run(self) -> dict:
        """Run the video test.

        Returns:
            Statistics dict with frame_count, duration, avg_fps.
        """
        self._running = True
        frame_count = 0
        start_time = time.time()
        window_name = f"Robot Dog Camera - {self.client.name}"

        if self.show:
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

        def _stop(_sig, _frame):
            logger.info("Stopping video tester...")
            self._running = False

        signal.signal(signal.SIGINT, _stop)
        if hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, _stop)

        try:
            for frame in self.client.stream():
                if not self._running:
                    break

                frame_count += 1

                if self.save_frames and frame_count % 30 == 1:
                    save_frame(frame, self.output_dir, prefix=self.client.name)

                if self.show:
                    info = self.client.get_info()
                    if info:
                        label = (
                            f"{info.width}x{info.height} "
                            f"FPS:{info.fps:.1f} "
                            f"Frames:{info.frame_number}"
                        )
                        cv2.putText(
                            frame,
                            label,
                            (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (0, 255, 0),
                            2,
                        )
                    cv2.imshow(window_name, frame)
                    key = cv2.waitKey(1) & 0xFF
                    if key == 27 or key == ord("q"):  # ESC or Q
                        self._running = False
                        break
                    if key == ord("s"):
                        save_frame(frame, self.output_dir, prefix=self.client.name)

                if self.max_frames and frame_count >= self.max_frames:
                    logger.info(f"Reached max_frames={self.max_frames}")
                    break
        finally:
            self.client.disconnect()
            if self.show:
                cv2.destroyWindow(window_name)

        duration = time.time() - start_time
        avg_fps = frame_count / duration if duration > 0 else 0.0
        stats = {
            "frame_count": frame_count,
            "duration_sec": round(duration, 2),
            "avg_fps": round(avg_fps, 2),
        }
        logger.info(f"Test finished: {stats}")
        return stats


def load_default_url(position: str = "front", interface: str = "ethernet") -> str:
    """Return default RTSP URL from config."""
    import yaml

    config_path = Path(__file__).parent.parent / "config" / "robot_dog.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return cfg["network"]["rtsp"][interface][position]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Test robot dog RTSP video stream")
    parser.add_argument("--url", "-u", help="RTSP URL (overrides defaults)")
    parser.add_argument("--position", "-p", choices=["front", "back"], default="front")
    parser.add_argument("--interface", "-i", choices=["wifi", "g20", "ethernet"], default="ethernet")
    parser.add_argument("--name", "-n", default="camera", help="Camera name for logging")
    parser.add_argument("--show", action="store_true", help="Display video window")
    parser.add_argument("--save-frames", action="store_true", help="Save sample frames")
    parser.add_argument("--output-dir", "-o", default="captures", help="Frame output directory")
    parser.add_argument("--max-frames", "-m", type=int, default=None, help="Stop after N frames")
    parser.add_argument("--no-reconnect", action="store_true", help="Disable auto-reconnect")
    args = parser.parse_args(argv)

    url = args.url or load_default_url(args.position, args.interface)
    name = args.name if args.name != "camera" else f"{args.position}_camera"

    logger.info(f"Starting RTSP test: {name} -> {url}")
    tester = VideoTester(
        url=url,
        name=name,
        show=args.show,
        save_frames=args.save_frames,
        output_dir=args.output_dir,
        max_frames=args.max_frames,
        reconnect=not args.no_reconnect,
    )
    stats = tester.run()
    print(stats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
