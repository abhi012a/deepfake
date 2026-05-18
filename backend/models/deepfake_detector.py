"""
Deepfake detection model inference module.
Uses prithivMLmods/deepfake-detector-model-v1 from Hugging Face.
"""
import torch
import logging
import numpy as np
from typing import List, Tuple, Dict
from PIL import Image
import cv2

from config import MODEL_NAME, MODEL_DEVICE, INPUT_SIZE

logger = logging.getLogger(__name__)


class DeepfakeDetector:
    """
    Deepfake detection using prithivMLmods/deepfake-detector-model-v1.
    """

    def __init__(self):
        """Initialize the deepfake detection model."""
        self.device = torch.device(MODEL_DEVICE)
        self.model = None
        self.processor = None
        self.load_model()

    def load_model(self):
        """
        Load the deepfake detection model from Hugging Face.
        """
        try:
            from transformers import AutoImageProcessor, AutoModelForImageClassification

            logger.info(f"Loading model: {MODEL_NAME}")
            logger.info(f"Device: {self.device}")

            # Load processor for image preprocessing
            self.processor = AutoImageProcessor.from_pretrained(MODEL_NAME)

            # Load model
            self.model = AutoModelForImageClassification.from_pretrained(MODEL_NAME)
            self.model = self.model.to(self.device)
            self.model.eval()  # Set to evaluation mode

            logger.info("Model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise

    def preprocess_image(self, image: np.ndarray) -> torch.Tensor:
        """
        Preprocess image for model inference.

        Args:
            image: Input image as numpy array (BGR or RGB)

        Returns:
            Preprocessed tensor ready for model input
        """
        # Convert BGR to RGB if needed
        if len(image.shape) == 3 and image.shape[2] == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image

        # Convert to PIL Image
        pil_image = Image.fromarray(image_rgb)

        # Use processor to prepare image
        inputs = self.processor(images=pil_image, return_tensors="pt")

        return inputs

    def predict(self, image: np.ndarray) -> Dict[str, float]:
        """
        Predict if image is fake or real using the deepfake detection model.

        Args:
            image: Input image as numpy array

        Returns:
            Dictionary with prediction scores
                {
                    "real": float (0-1),
                    "fake": float (0-1),
                    "label": str ("REAL" or "FAKE")
                }
        """
        try:
            with torch.no_grad():
                # Preprocess image
                inputs = self.preprocess_image(image)
                inputs = {k: v.to(self.device) for k, v in inputs.items()}

                # Run inference
                outputs = self.model(**inputs)
                logits = outputs.logits

                # Get probabilities
                probs = torch.nn.functional.softmax(logits, dim=-1)
                probs = probs.cpu().numpy()[0]

                # Get class labels from model config
                id2label = self.model.config.id2label
                
                # Find fake and real scores
                fake_score = 0.0
                real_score = 0.0
                
                # Try to find fake and real classes
                for idx, label in id2label.items():
                    label_lower = str(label).lower()
                    if 'fake' in label_lower or 'deepfake' in label_lower or 'manipulated' in label_lower:
                        fake_score = float(probs[idx])
                    elif 'real' in label_lower or 'authentic' in label_lower or 'genuine' in label_lower:
                        real_score = float(probs[idx])
                
                # If we couldn't find explicit labels, use index-based approach
                if fake_score == 0.0 or real_score == 0.0:
                    if len(probs) >= 2:
                        # Assume first class is real, second is fake
                        real_score = float(probs[0])
                        fake_score = float(probs[1])
                    else:
                        real_score = float(probs[0])
                        fake_score = 1.0 - real_score

                return {
                    "real": float(real_score),
                    "fake": float(fake_score),
                    "label": "FAKE" if fake_score > real_score else "REAL"
                }

        except Exception as e:
            logger.error(f"Error during prediction: {str(e)}")
            raise

    def batch_predict(self, images: List[np.ndarray]) -> List[Dict[str, float]]:
        """
        Run predictions on a batch of images.

        Args:
            images: List of input images

        Returns:
            List of prediction dictionaries
        """
        predictions = []
        for image in images:
            try:
                pred = self.predict(image)
                predictions.append(pred)
            except Exception as e:
                logger.error(f"Error predicting image: {str(e)}")
                predictions.append({
                    "real": 0.5,
                    "fake": 0.5,
                    "label": "ERROR",
                    "error": str(e)
                })

        return predictions

    def aggregate_predictions(
        self,
        predictions: List[Dict[str, float]],
        method: str = "average"
    ) -> Dict[str, float]:
        """
        Aggregate multiple predictions into a final score.

        Args:
            predictions: List of individual predictions
            method: Aggregation method ("average", "weighted", "max")

        Returns:
            Aggregated prediction dictionary
        """
        if not predictions:
            return {"real": 0.5, "fake": 0.5, "label": "REAL"}

        # Remove error predictions
        valid_preds = [p for p in predictions if p.get("label") != "ERROR"]

        if not valid_preds:
            return {"real": 0.5, "fake": 0.5, "label": "REAL"}

        if method == "average":
            real_scores = [p["real"] for p in valid_preds]
            fake_scores = [p["fake"] for p in valid_preds]

            avg_real = np.mean(real_scores)
            avg_fake = np.mean(fake_scores)

        elif method == "max":
            # Use the prediction with highest confidence
            max_pred = max(valid_preds, key=lambda x: max(x["real"], x["fake"]))
            avg_real = max_pred["real"]
            avg_fake = max_pred["fake"]

        elif method == "weighted":
            # Weight by confidence
            confidences = [max(p["real"], p["fake"]) for p in valid_preds]
            total_conf = sum(confidences)

            if total_conf > 0:
                weights = [c / total_conf for c in confidences]
                avg_real = sum(p["real"] * w for p, w in zip(valid_preds, weights))
                avg_fake = sum(p["fake"] * w for p, w in zip(valid_preds, weights))
            else:
                avg_real = np.mean([p["real"] for p in valid_preds])
                avg_fake = np.mean([p["fake"] for p in valid_preds])
        else:
            avg_real = np.mean([p["real"] for p in valid_preds])
            avg_fake = np.mean([p["fake"] for p in valid_preds])

        return {
            "real": float(avg_real),
            "fake": float(avg_fake),
            "label": "FAKE" if avg_fake > avg_real else "REAL",
            "confidence": float(max(avg_real, avg_fake))
        }
        valid_preds = [p for p in predictions if "error" not in p]

        if not valid_preds:
            return {"real": 0.5, "fake": 0.5, "label": "REAL"}

        if method == "average":
            real_scores = [p["real"] for p in valid_preds]
            fake_scores = [p["fake"] for p in valid_preds]

            avg_real = np.mean(real_scores)
            avg_fake = np.mean(fake_scores)

        elif method == "max":
            # Use the prediction with highest confidence
            max_pred = max(valid_preds, key=lambda x: max(x["real"], x["fake"]))
            avg_real = max_pred["real"]
            avg_fake = max_pred["fake"]

        elif method == "weighted":
            # Weight by confidence
            confidences = [max(p["real"], p["fake"]) for p in valid_preds]
            total_conf = sum(confidences)

            if total_conf > 0:
                weights = [c / total_conf for c in confidences]
                avg_real = sum(p["real"] * w for p, w in zip(valid_preds, weights))
                avg_fake = sum(p["fake"] * w for p, w in zip(valid_preds, weights))
            else:
                avg_real = np.mean([p["real"] for p in valid_preds])
                avg_fake = np.mean([p["fake"] for p in valid_preds])

        return {
            "real": float(avg_real),
            "fake": float(avg_fake),
            "label": "FAKE" if avg_fake > avg_real else "REAL",
            "confidence": float(max(avg_real, avg_fake))
        }

