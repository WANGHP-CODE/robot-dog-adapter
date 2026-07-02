"""Quick test for Hikvision dual-light camera RTSP stream.

Default channel mapping for Hikvision dual-light cameras:
- 101: visible light main stream
- 102: visible light sub stream
- 201: thermal imaging main stream
- 202: thermal imaging sub stream
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.video_tester import main

if __name__ == "__main__":
    # Example for Hikvision dual-light camera
    # Replace password and channel as needed
    sys.exit(
        main(
            [
                "--url", "rtsp://admin:3edc$RFV@192.168.110.220:554/Streaming/Channels/101",
                "--name", "hikvision_visible",
                "--show",
            ]
        )
    )
