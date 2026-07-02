"""Quick test for front camera RTSP stream via ethernet."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.video_tester import main

if __name__ == "__main__":
    # Default: test front camera via ethernet port
    sys.exit(
        main(
            [
                "--position", "front",
                "--interface", "ethernet",
                "--name", "front_camera",
            ]
        )
    )
