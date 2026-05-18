"""
Face detection module using MediaPipe Face Detection.
Provides efficient face region detection and extraction.
"""
import cv2
import logging
from typing import List, Tuple, Optional
import numpy as np

# Try to import MediaPipe if available; if not, we'll use OpenCV fallback
try:
    import mediapipe as mp  # type: ignore
except Exception:
    mp = None

from config import MIN_FACE_SIZE, FACE_CONFIDENCE_THRESHOLD

logger = logging.getLogger(__name__)


class FaceDetector:
    """Detect and extract face regions from images."""

    def __init__(self):
        """Initialize MediaPipe face detection."""
        self.use_mediapipe = False
        # Prefer mediapipe when it's available and has expected APIs
        if mp is not None and hasattr(mp, 'solutions'):
            try:
                self.mp_face_detection = mp.solutions.face_detection
                self.face_detection = self.mp_face_detection.FaceDetection(
                    model_selection=1,
                    min_detection_confidence=FACE_CONFIDENCE_THRESHOLD
                )
                self.use_mediapipe = True
            except Exception:
                logger.warning("MediaPipe present but failed to initialize; falling back to OpenCV detector")

        # OpenCV Haar cascade fallback
        if not getattr(self, 'use_mediapipe', False):
            haar_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            try:
                self.cv_face_cascade = cv2.CascadeClassifier(haar_path)
                if self.cv_face_cascade.empty():
                    raise RuntimeError("Failed to load Haar cascade")
                logger.info("Using OpenCV Haar cascade for face detection (fallback)")
            except Exception as e:
                logger.error(f"OpenCV Haar cascade failed to initialize: {e}")
                self.cv_face_cascade = None

    def detect_faces(self, image: np.ndarray) -> List[dict]:
        """
        Detect faces in an image.

        Args:
            image: Input image as numpy array (BGR format)

        Returns:
            List of detected faces with bounding boxes and confidence scores

        Raises:
            ValueError: If image is invalid
        """
        if image is None or len(image.shape) < 2:
            raise ValueError("Invalid image format")

        faces = []
        height, width = image.shape[:2]

        if getattr(self, 'use_mediapipe', False):
            # Convert BGR to RGB for MediaPipe
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.face_detection.process(image_rgb)
            if results and getattr(results, 'detections', None):
                for detection in results.detections:
                    bbox = detection.location_data.bounding_box
                    x_min = int(bbox.xmin * width)
                    y_min = int(bbox.ymin * height)
                    face_width = int(bbox.width * width)
                    face_height = int(bbox.height * height)

                    x_max = x_min + face_width
                    y_max = y_min + face_height

                    x_min = max(0, x_min)
                    y_min = max(0, y_min)
                    x_max = min(width, x_max)
                    y_max = min(height, y_max)

                    face_width = x_max - x_min
                    face_height = y_max - y_min

                    if face_width >= MIN_FACE_SIZE and face_height >= MIN_FACE_SIZE:
                        confidence = float(detection.score[0]) if getattr(detection, 'score', None) else 0.0
                        faces.append({
                            "bbox": (x_min, y_min, x_max, y_max),
                            "confidence": confidence,
                            "width": face_width,
                            "height": face_height,
                            "area": face_width * face_height
                        })
        else:
            # OpenCV Haar cascade fallback (grayscale detection)
            if getattr(self, 'cv_face_cascade', None) is None:
                logger.debug("No face detector available")
                return []

            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            rects = self.cv_face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5,
                                                         minSize=(MIN_FACE_SIZE, MIN_FACE_SIZE))
            for (x, y, w, h) in rects:
                x_min, y_min, x_max, y_max = int(x), int(y), int(x + w), int(y + h)
                faces.append({
                    "bbox": (x_min, y_min, x_max, y_max),
                    "confidence": 1.0,
                    "width": w,
                    "height": h,
                    "area": w * h
                })

        logger.debug(f"Detected {len(faces)} faces in image")
        return faces

    def extract_face_crops(
        self,
        image: np.ndarray,
        faces: List[dict],
        padding: float = 0.1
    ) -> List[Tuple[np.ndarray, dict]]:
        """
        Extract face crops from image with padding.

        Args:
            image: Input image
            faces: List of detected faces
            padding: Padding percentage around face (0.1 = 10%)

        Returns:
            List of tuples (face_crop, face_info)
        """
        height, width = image.shape[:2]
        face_crops = []

        for face in faces:
            x_min, y_min, x_max, y_max = face["bbox"]
            face_width = x_max - x_min
            face_height = y_max - y_min

            # Add padding
            pad_x = int(face_width * padding)
            pad_y = int(face_height * padding)

            x_min = max(0, x_min - pad_x)
            y_min = max(0, y_min - pad_y)
            x_max = min(width, x_max + pad_x)
            y_max = min(height, y_max + pad_y)

            # Extract crop
            face_crop = image[y_min:y_max, x_min:x_max].copy()

            if face_crop.size > 0:
                face_crops.append((
                    face_crop,
                    {
                        "original_bbox": face["bbox"],
                        "padded_bbox": (x_min, y_min, x_max, y_max),
                        "confidence": face["confidence"]
                    }
                ))

        return face_crops

    def draw_faces(
        self,
        image: np.ndarray,
        faces: List[dict],
        color: Tuple[int, int, int] = (0, 255, 0),
        thickness: int = 2
    ) -> np.ndarray:
        """
        Draw bounding boxes around detected faces.

        Args:
            image: Input image
            faces: List of detected faces
            color: Box color (BGR)
            thickness: Line thickness

        Returns:
            Image with drawn bounding boxes
        """
        output_image = image.copy()
        for face in faces:
            x_min, y_min, x_max, y_max = face["bbox"]
            cv2.rectangle(output_image, (x_min, y_min), (x_max, y_max), color, thickness)
            confidence = face.get("confidence", 0)
            cv2.putText(
                output_image,
                f"{confidence:.2f}",
                (x_min, y_min - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1
            )
        return output_image

    def __del__(self):
        """Cleanup resources."""
        if hasattr(self, 'face_detection'):
            self.face_detection.close()
