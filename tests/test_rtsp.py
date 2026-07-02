"""Unit tests for RTSP client."""

import unittest
from unittest.mock import MagicMock, patch

import cv2
import numpy as np

from src.rtsp_client import RTSPClient


class TestRTSPClient(unittest.TestCase):
    """Test RTSPClient behavior with mocked OpenCV."""

    @patch("src.rtsp_client.cv2.VideoCapture")
    def test_connect_success(self, mock_cap_class):
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_cap.get.side_effect = lambda prop: {
            cv2.CAP_PROP_FRAME_WIDTH: 1920,
            cv2.CAP_PROP_FRAME_HEIGHT: 1080,
            cv2.CAP_PROP_FPS: 30.0,
        }.get(prop, 0)
        mock_cap_class.return_value = mock_cap

        client = RTSPClient("rtsp://test")
        self.assertTrue(client.connect())
        self.assertTrue(client.is_connected())
        info = client.get_info()
        self.assertEqual(info.width, 1920)
        self.assertEqual(info.height, 1080)

    @patch("src.rtsp_client.cv2.VideoCapture")
    def test_read_frame(self, mock_cap_class):
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_cap.read.return_value = (True, np.zeros((480, 640, 3), dtype=np.uint8))
        mock_cap.get.return_value = 30.0
        mock_cap_class.return_value = mock_cap

        client = RTSPClient("rtsp://test", reconnect=False)
        client.connect()
        frame = client.read()
        self.assertIsNotNone(frame)
        self.assertEqual(frame.shape, (480, 640, 3))

    @patch("src.rtsp_client.cv2.VideoCapture")
    def test_connect_failure(self, mock_cap_class):
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = False
        mock_cap_class.return_value = mock_cap

        client = RTSPClient("rtsp://test", reconnect=False)
        self.assertFalse(client.connect())
        self.assertFalse(client.is_connected())


if __name__ == "__main__":
    import cv2

    unittest.main()
