"""RTSP client for robot dog cameras.

Supports front/rear camera streams from 智身科技 robot dogs.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator, Optional

import cv2
import numpy as np

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class FrameInfo:
    """Metadata for a captured frame."""

    frame_number: int
    timestamp: float
    width: int
    height: int
    fps: float


class RTSPClient:
    """RTSP stream client for robot dog cameras."""

    def __init__(
        self,
        url: str,
        name: str = "camera",
        reconnect: bool = True,
        reconnect_interval: float = 3.0,
        timeout_ms: int = 5000,
    ) -> None:
        """Initialize RTSP client.

        Args:
            url: RTSP stream URL, e.g. rtsp://192.168.168.168:8554/front
            name: Camera name for logging
            reconnect: Whether to auto-reconnect on disconnect
            reconnect_interval: Seconds between reconnection attempts
            timeout_ms: OpenCV capture timeout in milliseconds
        """
        self.url = url
        self.name = name
        self.reconnect = reconnect
        self.reconnect_interval = reconnect_interval
        self.timeout_ms = timeout_ms
        self._cap: Optional[cv2.VideoCapture] = None
        self._frame_count = 0
        self._last_log_time = 0.0
        self._log_interval = 5.0

    def connect(self) -> bool:
        """Open the RTSP stream."""
        logger.info(f"[{self.name}] Connecting to {self.url} ...")
        cap = cv2.VideoCapture(self.url, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, self.timeout_ms)
        cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, self.timeout_ms)

        if not cap.isOpened():
            logger.error(f"[{self.name}] Failed to open RTSP stream: {self.url}")
            return False

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        logger.info(f"[{self.name}] Connected: {width}x{height} @ {fps:.2f} FPS")
        self._cap = cap
        self._frame_count = 0
        return True

    def disconnect(self) -> None:
        """Release the RTSP stream."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
            logger.info(f"[{self.name}] Disconnected")

    def is_connected(self) -> bool:
        """Check if stream is currently open."""
        return self._cap is not None and self._cap.isOpened()

    def read(self) -> Optional[np.ndarray]:
        """Read a single frame.

        Returns:
            BGR image as numpy array, or None on failure.
        """
        while True:
            if self._cap is None or not self._cap.isOpened():
                if not self.reconnect:
                    return None
                if not self.connect():
                    time.sleep(self.reconnect_interval)
                    continue

            ret, frame = self._cap.read()
            if not ret or frame is None:
                logger.warning(f"[{self.name}] Frame read failed, reconnecting...")
                self.disconnect()
                if not self.reconnect:
                    return None
                time.sleep(self.reconnect_interval)
                continue

            self._frame_count += 1
            self._maybe_log_status()
            return frame

    def stream(self) -> Iterator[np.ndarray]:
        """Yield frames continuously until interrupted."""
        try:
            while True:
                frame = self.read()
                if frame is None:
                    break
                yield frame
        finally:
            self.disconnect()

    def get_info(self) -> Optional[FrameInfo]:
        """Get current stream metadata."""
        if self._cap is None or not self._cap.isOpened():
            return None
        return FrameInfo(
            frame_number=self._frame_count,
            timestamp=time.time(),
            width=int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            height=int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            fps=self._cap.get(cv2.CAP_PROP_FPS),
        )

    def _maybe_log_status(self) -> None:
        now = time.time()
        if now - self._last_log_time >= self.log_interval:
            info = self.get_info()
            if info:
                logger.info(
                    f"[{self.name}] Frames={info.frame_number}, "
                    f"Resolution={info.width}x{info.height}, FPS={info.fps:.2f}"
                )
            self._last_log_time = now

    @property
    def log_interval(self) -> float:
        return self._log_interval

    @log_interval.setter
    def log_interval(self, value: float) -> None:
        self._log_interval = max(1.0, value)


def save_frame(frame: np.ndarray, output_dir: str, prefix: str = "capture") -> str:
    """Save a single frame to disk."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(output_dir, f"{prefix}_{timestamp}_{int(time.time()*1000)%1000}.jpg")
    cv2.imwrite(filename, frame)
    logger.info(f"Saved frame: {filename}")
    return filename
