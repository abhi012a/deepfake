"""
Utility functions for frame extraction from video files.
Uses FFmpeg for efficient video processing.
"""
import cv2
import os
import logging
from pathlib import Path
from typing import List, Tuple
from config import TEMP_DIR, MAX_FRAMES_TO_PROCESS

logger = logging.getLogger(__name__)


class FrameExtractor:
    """Extract frames from video files at regular intervals."""

    @staticmethod
    def extract_frames(video_path: str, max_frames: int = MAX_FRAMES_TO_PROCESS) -> List[Tuple[str, int]]:
        """
        Extract frames from video file.

        Args:
            video_path: Path to the video file
            max_frames: Maximum number of frames to extract

        Returns:
            List of tuples containing (frame_path, frame_number)

        Raises:
            ValueError: If video cannot be opened or contains no frames
        """
        frame_list = []
        video_name = Path(video_path).stem

        try:
            # Open video file
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError(f"Cannot open video file: {video_path}")

            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)

            if total_frames == 0:
                raise ValueError("Video file contains no frames")

            # Calculate frame interval for uniform sampling
            frame_interval = max(1, total_frames // max_frames)

            frame_count = 0
            extracted_count = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Extract frame at regular intervals
                if frame_count % frame_interval == 0 and extracted_count < max_frames:
                    # Create temp frame filename
                    frame_path = os.path.join(
                        TEMP_DIR,
                        f"{video_name}_frame_{extracted_count:04d}.jpg"
                    )

                    # Save frame
                    cv2.imwrite(frame_path, frame)
                    frame_list.append((frame_path, frame_count))
                    extracted_count += 1

                frame_count += 1

            cap.release()

            logger.info(
                f"Extracted {extracted_count} frames from {video_name} "
                f"(total frames: {total_frames}, fps: {fps:.2f})"
            )

            if not frame_list:
                raise ValueError("No frames could be extracted from the video")

            return frame_list

        except Exception as e:
            logger.error(f"Error extracting frames: {str(e)}")
            raise

    @staticmethod
    def cleanup_frames(frame_paths: List[str]) -> None:
        """
        Delete temporary frame files.

        Args:
            frame_paths: List of frame file paths to delete
        """
        for frame_path in frame_paths:
            try:
                if os.path.exists(frame_path):
                    os.remove(frame_path)
            except Exception as e:
                logger.warning(f"Could not delete frame {frame_path}: {str(e)}")

    @staticmethod
    def get_video_info(video_path: str) -> dict:
        """
        Get metadata about a video file.

        Args:
            video_path: Path to the video file

        Returns:
            Dictionary with video metadata
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")

        info = {
            "total_frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            "fps": cap.get(cv2.CAP_PROP_FPS),
            "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "duration_seconds": int(
                cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
            ),
        }
        cap.release()
        return info
