"""
Mock Hybrid Deepfake Detector
Used as a lightweight fallback when real PyTorch models are unavailable.
Provides batch_predict, predict, and aggregate_predictions with simple image heuristics.
"""
import cv2
import numpy as np
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class MockHybridDetector:
    """Simple heuristic-based detector for demo purposes."""

    def __init__(self):
        logger.info("Initialized MockHybridDetector (fallback)")

    def _score_image(self, image: np.ndarray) -> float:
        """Return a fake_probability score between 0 and 1 based on heuristics.

        Heuristics used (simple and not authoritative):
        - Laplacian variance (blurriness): very low variance -> higher fake score
        - Color channel variance: unusually low color variance -> higher fake score
        - Edge density: very low edge density -> higher fake score
        Combines features into a normalized fake probability.
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            lap = cv2.Laplacian(gray, cv2.CV_64F)
            lap_var = float(np.var(lap))
            # Normalize lap_var roughly
            lap_score = 1.0 - (np.tanh(lap_var / 1000.0))

            # Color variance
            if len(image.shape) == 3:
                color_var = float(np.mean(np.var(image.reshape(-1, 3), axis=0)))
            else:
                color_var = float(np.var(image))
            color_score = 1.0 - (np.tanh(color_var / 100.0))

            # Edge density
            edges = cv2.Canny(gray.astype('uint8'), 100, 200)
            edge_density = float(np.sum(edges > 0)) / (gray.shape[0] * gray.shape[1] + 1e-9)
            edge_score = 1.0 - np.tanh(edge_density * 10.0)

            # Combine scores
            combined = 0.5 * lap_score + 0.3 * color_score + 0.2 * edge_score

            # Clamp
            fake_prob = float(max(0.0, min(1.0, combined)))
            return fake_prob
        except Exception as e:
            logger.debug(f"Mock scoring failed: {e}")
            return 0.5

    def predict(self, image: np.ndarray) -> Dict[str, Any]:
        p = self._score_image(image)
        real_p = 1.0 - p
        confidence = float(max(p, real_p))
        verdict = "FAKE" if p > 0.5 else "REAL"
        return {
            "verdict": verdict,
            "fake_probability": float(p),
            "real_probability": float(real_p),
            "confidence": confidence,
            "model_predictions": {"mock": {"fake_probability": float(p), "real_probability": float(real_p)}}
        }

    def batch_predict(self, images: List[np.ndarray]) -> List[Dict[str, Any]]:
        return [self.predict(img) for img in images]

    def aggregate_predictions(self, predictions: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not predictions:
            return {"verdict": "UNCERTAIN", "fake_probability": 0.5, "real_probability": 0.5, "confidence": 0.5}
        fake_probs = [float(p.get("fake_probability", 0.5)) for p in predictions]
        avg_fake = float(np.mean(fake_probs))
        avg_real = 1.0 - avg_fake
        if avg_fake > 0.6:
            verdict = "FAKE"
        elif avg_fake < 0.4:
            verdict = "REAL"
        else:
            verdict = "UNCERTAIN"

        return {
            "verdict": verdict,
            "fake_probability": avg_fake,
            "real_probability": avg_real,
            "confidence": float(max(avg_fake, avg_real)),
            "explanation": "Mock heuristic ensemble (not a real model)"
        }
