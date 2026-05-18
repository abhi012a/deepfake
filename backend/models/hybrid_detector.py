"""
Hybrid Deepfake Detection Pipeline
Uses ConvNeXt (primary), Xception (verification), and CLIP (semantic consistency)
"""
import torch
import torch.nn.functional as F
import logging
import numpy as np
from typing import List, Tuple, Dict, Optional
from PIL import Image
import cv2
from transformers import (
    AutoImageProcessor, 
    AutoModelForImageClassification,
    CLIPProcessor,
    CLIPModel
)
import timm

from config import MODEL_DEVICE, INPUT_SIZE

logger = logging.getLogger(__name__)


class HybridDeepfakeDetector:
    """
    Hybrid deepfake detection using:
    - ConvNeXt for primary classification
    - Xception for secondary verification
    - CLIP ViT-L/14 for semantic consistency
    """

    def __init__(self):
        """Initialize all three models."""
        self.device = torch.device(MODEL_DEVICE)
        self.convnext_model = None
        self.convnext_processor = None
        self.xception_model = None
        self.xception_processor = None
        self.clip_model = None
        self.clip_processor = None
        
        # Model weights for ensemble voting
        self.weights = {
            'convnext': 0.5,  # Primary model - highest weight
            'xception': 0.3,   # Verification model
            'clip': 0.2        # Semantic consistency
        }
        
        # Confidence thresholds
        self.uncertain_threshold = 0.15  # If difference < 15%, mark as UNCERTAIN
        self.min_confidence = 0.6  # Minimum confidence for REAL/FAKE
        
        self.load_models()

    def load_models(self):
        """Load all three models."""
        try:
            logger.info("Loading ConvNeXt deepfake model (primary)...")
            self._load_convnext()
            
            logger.info("Loading Xception model (verification)...")
            self._load_xception()
            
            logger.info("Loading CLIP ViT-L/14 model (semantic consistency)...")
            self._load_clip()
            
            logger.info("All models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load models: {str(e)}")
            raise

    def _load_convnext(self):
        """Load ConvNeXt deepfake detection model."""
        try:
            # Try to load a ConvNeXt-based deepfake model
            # Using a known deepfake detection model or fallback to generic ConvNeXt
            model_name = "prithivMLmods/deepfake-detector-model-v1"
            
            try:
                self.convnext_processor = AutoImageProcessor.from_pretrained(model_name)
                self.convnext_model = AutoModelForImageClassification.from_pretrained(model_name)
                self.convnext_model = self.convnext_model.to(self.device)
                self.convnext_model.eval()
                logger.info(f"Loaded deepfake detection model: {model_name}")
            except Exception as e:
                logger.warning(f"Could not load {model_name}, using timm ConvNeXt: {str(e)}")
                # Fallback to timm ConvNeXt
                try:
                    self.convnext_model = timm.create_model(
                        'convnext_tiny', 
                        pretrained=True,
                        num_classes=2
                    )
                    self.convnext_model = self.convnext_model.to(self.device)
                    self.convnext_model.eval()
                    
                    # Create a simple processor
                    from torchvision import transforms
                    self.convnext_transform = transforms.Compose([
                        transforms.Resize(INPUT_SIZE),
                        transforms.ToTensor(),
                        transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                                           std=[0.229, 0.224, 0.225])
                    ])
                    logger.info("Loaded ConvNeXt from timm as fallback")
                except Exception as e2:
                    logger.error(f"Failed to load ConvNeXt fallback: {str(e2)}")
                    raise
                
        except Exception as e:
            logger.error(f"Failed to load ConvNeXt model: {str(e)}")
            raise

    def _load_xception(self):
        """Load Xception model for verification."""
        try:
            # Try to load Xception from timm or use Keras-style Xception
            try:
                self.xception_model = timm.create_model(
                    'xception',
                    pretrained=True,
                    num_classes=2
                )
                self.xception_model = self.xception_model.to(self.device)
                self.xception_model.eval()
                
                from torchvision import transforms
                self.xception_transform = transforms.Compose([
                    transforms.Resize((299, 299)),  # Xception input size
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.5, 0.5, 0.5], 
                                       std=[0.5, 0.5, 0.5])
                ])
                logger.info("Loaded Xception model from timm")
            except Exception as e:
                logger.warning(f"Could not load Xception from timm: {str(e)}")
                # Try alternative approach
                raise
                
        except Exception as e:
            logger.error(f"Failed to load Xception model: {str(e)}")
            # Continue without Xception if it fails
            self.xception_model = None
            logger.warning("Continuing without Xception model")

    def _load_clip(self):
        """Load CLIP ViT-L/14 model for semantic consistency."""
        try:
            model_name = "openai/clip-vit-large-patch14"
            self.clip_processor = CLIPProcessor.from_pretrained(model_name)
            self.clip_model = CLIPModel.from_pretrained(model_name)
            self.clip_model = self.clip_model.to(self.device)
            self.clip_model.eval()
            logger.info(f"Loaded CLIP model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to load CLIP model: {str(e)}")
            # Continue without CLIP if it fails
            self.clip_model = None
            logger.warning("Continuing without CLIP model")

    def preprocess_for_convnext(self, image: np.ndarray) -> torch.Tensor:
        """Preprocess image for ConvNeXt model."""
        if hasattr(self, 'convnext_processor') and self.convnext_processor:
            # Convert BGR to RGB
            if len(image.shape) == 3 and image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image
            
            pil_image = Image.fromarray(image_rgb)
            inputs = self.convnext_processor(images=pil_image, return_tensors="pt")
            return {k: v.to(self.device) for k, v in inputs.items()}
        else:
            # Use manual transform
            if len(image.shape) == 3 and image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image
            
            pil_image = Image.fromarray(image_rgb)
            tensor = self.convnext_transform(pil_image)
            return {"pixel_values": tensor.unsqueeze(0).to(self.device)}

    def preprocess_for_xception(self, image: np.ndarray) -> torch.Tensor:
        """Preprocess image for Xception model."""
        if len(image.shape) == 3 and image.shape[2] == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image
        
        pil_image = Image.fromarray(image_rgb)
        tensor = self.xception_transform(pil_image)
        return tensor.unsqueeze(0).to(self.device)

    def preprocess_for_clip(self, image: np.ndarray) -> Dict[str, torch.Tensor]:
        """Preprocess image for CLIP model."""
        if len(image.shape) == 3 and image.shape[2] == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image
        
        pil_image = Image.fromarray(image_rgb)
        inputs = self.clip_processor(images=pil_image, return_tensors="pt")
        return {k: v.to(self.device) for k, v in inputs.items()}

    def predict_convnext(self, image: np.ndarray) -> Dict[str, float]:
        """Get prediction from ConvNeXt model."""
        try:
            with torch.no_grad():
                inputs = self.preprocess_for_convnext(image)
                
                # Handle different input formats
                if "pixel_values" in inputs:
                    outputs = self.convnext_model(pixel_values=inputs["pixel_values"])
                elif hasattr(self.convnext_model, '__call__'):
                    # Try direct call
                    if isinstance(inputs, dict):
                        outputs = self.convnext_model(**inputs)
                    else:
                        outputs = self.convnext_model(inputs)
                else:
                    outputs = self.convnext_model(**inputs)
                
                # Extract logits
                if hasattr(outputs, 'logits'):
                    logits = outputs.logits
                elif hasattr(outputs, 'logit'):
                    logits = outputs.logit
                else:
                    logits = outputs
                
                # Handle tensor dimensions
                if isinstance(logits, torch.Tensor):
                    if logits.dim() > 1:
                        logits = logits[0]
                    probs = F.softmax(logits, dim=-1).cpu().numpy()
                else:
                    probs = logits
                
                # Handle different label formats
                if len(probs) >= 2:
                    # Check model config for label order
                    if hasattr(self.convnext_model, 'config') and hasattr(self.convnext_model.config, 'id2label'):
                        id2label = self.convnext_model.config.id2label
                        # Try to determine which is real vs fake
                        real_idx = 0
                        fake_idx = 1
                        for idx, label in id2label.items():
                            label_lower = str(label).lower()
                            if 'fake' in label_lower or 'deepfake' in label_lower:
                                fake_idx = idx
                            elif 'real' in label_lower or 'authentic' in label_lower:
                                real_idx = idx
                        real_score = float(probs[real_idx])
                        fake_score = float(probs[fake_idx])
                    else:
                        # Default: assume first is real, second is fake
                        real_score = float(probs[0])
                        fake_score = float(probs[1])
                else:
                    real_score = float(probs[0])
                    fake_score = 1.0 - real_score
                
                return {
                    "real": real_score,
                    "fake": fake_score,
                    "confidence": float(max(real_score, fake_score))
                }
        except Exception as e:
            logger.error(f"ConvNeXt prediction error: {str(e)}")
            return {"real": 0.5, "fake": 0.5, "confidence": 0.5}

    def predict_xception(self, image: np.ndarray) -> Dict[str, float]:
        """Get prediction from Xception model."""
        if self.xception_model is None:
            return {"real": 0.5, "fake": 0.5, "confidence": 0.5}
        
        try:
            with torch.no_grad():
                tensor = self.preprocess_for_xception(image)
                outputs = self.xception_model(tensor)
                
                if hasattr(outputs, 'logits'):
                    logits = outputs.logits[0]
                else:
                    logits = outputs[0]
                
                probs = F.softmax(logits, dim=-1).cpu().numpy()
                
                if len(probs) >= 2:
                    real_score = float(probs[0])
                    fake_score = float(probs[1])
                else:
                    real_score = float(probs[0])
                    fake_score = 1.0 - real_score
                
                return {
                    "real": real_score,
                    "fake": fake_score,
                    "confidence": float(max(real_score, fake_score))
                }
        except Exception as e:
            logger.error(f"Xception prediction error: {str(e)}")
            return {"real": 0.5, "fake": 0.5, "confidence": 0.5}

    def predict_clip_semantic(self, image: np.ndarray) -> Dict[str, float]:
        """
        Use CLIP to check semantic consistency.
        Compares image features against text prompts for real vs fake.
        """
        if self.clip_model is None:
            return {"real": 0.5, "fake": 0.5, "confidence": 0.5}
        
        try:
            with torch.no_grad():
                # Preprocess image
                image_inputs = self.preprocess_for_clip(image)
                
                # Text prompts for real vs fake
                text_prompts = [
                    "a real authentic photograph of a person",
                    "a genuine unaltered photo",
                    "a manipulated deepfake image",
                    "an AI-generated fake photo"
                ]
                
                text_inputs = self.clip_processor(
                    text=text_prompts, 
                    return_tensors="pt", 
                    padding=True
                )
                text_inputs = {k: v.to(self.device) for k, v in text_inputs.items()}
                
                # Get image and text features
                image_features = self.clip_model.get_image_features(**image_inputs)
                text_features = self.clip_model.get_text_features(**text_inputs)
                
                # Normalize features
                image_features = F.normalize(image_features, dim=-1)
                text_features = F.normalize(text_features, dim=-1)
                
                # Compute similarity scores
                similarities = (image_features @ text_features.T).cpu().numpy()[0]
                
                # Real prompts (first 2) vs Fake prompts (last 2)
                real_similarity = float(np.mean(similarities[:2]))
                fake_similarity = float(np.mean(similarities[2:]))
                
                # Convert to probabilities
                total = real_similarity + fake_similarity
                if total > 0:
                    real_score = real_similarity / total
                    fake_score = fake_similarity / total
                else:
                    real_score = 0.5
                    fake_score = 0.5
                
                confidence = float(abs(real_score - fake_score))
                
                return {
                    "real": real_score,
                    "fake": fake_score,
                    "confidence": confidence
                }
        except Exception as e:
            logger.error(f"CLIP semantic prediction error: {str(e)}")
            return {"real": 0.5, "fake": 0.5, "confidence": 0.5}

    def weighted_ensemble_vote(
        self,
        convnext_pred: Dict[str, float],
        xception_pred: Dict[str, float],
        clip_pred: Dict[str, float]
    ) -> Dict[str, any]:
        """
        Perform weighted ensemble voting across all three models.
        
        Returns:
            Dictionary with verdict (REAL/FAKE/UNCERTAIN), confidence, and explanation
        """
        # Normalize weights based on available models
        available_weights = {}
        total_weight = 0.0
        
        if self.convnext_model:
            available_weights['convnext'] = self.weights['convnext']
            total_weight += self.weights['convnext']
        
        if self.xception_model:
            available_weights['xception'] = self.weights['xception']
            total_weight += self.weights['xception']
        
        if self.clip_model:
            available_weights['clip'] = self.weights['clip']
            total_weight += self.weights['clip']
        
        # Normalize weights
        if total_weight > 0:
            normalized_weights = {k: v / total_weight for k, v in available_weights.items()}
        else:
            # Fallback if no models available
            normalized_weights = {'convnext': 1.0}
        
        # Weighted average of predictions
        weighted_real = 0.0
        weighted_fake = 0.0
        weighted_confidence = 0.0
        
        if 'convnext' in normalized_weights:
            weight = normalized_weights['convnext']
            weighted_real += convnext_pred['real'] * weight
            weighted_fake += convnext_pred['fake'] * weight
            weighted_confidence += convnext_pred['confidence'] * weight
        
        if 'xception' in normalized_weights:
            weight = normalized_weights['xception']
            weighted_real += xception_pred['real'] * weight
            weighted_fake += xception_pred['fake'] * weight
            weighted_confidence += xception_pred['confidence'] * weight
        
        if 'clip' in normalized_weights:
            weight = normalized_weights['clip']
            weighted_real += clip_pred['real'] * weight
            weighted_fake += clip_pred['fake'] * weight
            weighted_confidence += clip_pred['confidence'] * weight
        
        # Determine verdict
        score_diff = abs(weighted_real - weighted_fake)
        max_score = max(weighted_real, weighted_fake)
        
        # Check for uncertainty
        if score_diff < self.uncertain_threshold or max_score < self.min_confidence:
            verdict = "UNCERTAIN"
            explanation = (
                f"Models show conflicting or low-confidence predictions "
                f"(difference: {score_diff:.2%}, max confidence: {max_score:.2%}). "
                f"Unable to determine with sufficient certainty."
            )
        elif weighted_fake > weighted_real:
            verdict = "FAKE"
            explanation = (
                f"Multiple models indicate manipulation. "
                f"ConvNeXt: {convnext_pred['fake']:.2%} fake, "
                f"Xception: {xception_pred['fake']:.2%} fake, "
                f"CLIP semantic: {clip_pred['fake']:.2%} fake."
            )
        else:
            verdict = "REAL"
            explanation = (
                f"Models indicate authenticity. "
                f"ConvNeXt: {convnext_pred['real']:.2%} real, "
                f"Xception: {xception_pred['real']:.2%} real, "
                f"CLIP semantic: {clip_pred['real']:.2%} real."
            )
        
        return {
            "verdict": verdict,
            "confidence": float(max_score),
            "real_probability": float(weighted_real),
            "fake_probability": float(weighted_fake),
            "explanation": explanation,
            "model_predictions": {
                "convnext": {
                    "real": float(convnext_pred['real']),
                    "fake": float(convnext_pred['fake']),
                    "confidence": float(convnext_pred['confidence'])
                },
                "xception": {
                    "real": float(xception_pred['real']),
                    "fake": float(xception_pred['fake']),
                    "confidence": float(xception_pred['confidence'])
                },
                "clip": {
                    "real": float(clip_pred['real']),
                    "fake": float(clip_pred['fake']),
                    "confidence": float(clip_pred['confidence'])
                }
            },
            "ensemble_weights": normalized_weights
        }

    def predict(self, image: np.ndarray) -> Dict[str, any]:
        """
        Run hybrid prediction on a single image.
        
        Args:
            image: Input image as numpy array (BGR format)
        
        Returns:
            Dictionary with verdict, confidence, probabilities, and explanation
        """
        # Get predictions from all three models
        convnext_pred = self.predict_convnext(image)
        xception_pred = self.predict_xception(image)
        clip_pred = self.predict_clip_semantic(image)
        
        # Perform weighted ensemble voting
        result = self.weighted_ensemble_vote(convnext_pred, xception_pred, clip_pred)
        
        return result

    def batch_predict(self, images: List[np.ndarray]) -> List[Dict[str, any]]:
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
                    "verdict": "UNCERTAIN",
                    "confidence": 0.0,
                    "real_probability": 0.5,
                    "fake_probability": 0.5,
                    "explanation": f"Error during prediction: {str(e)}",
                    "error": str(e)
                })
        
        return predictions

    def aggregate_predictions(
        self,
        predictions: List[Dict[str, any]],
        method: str = "weighted"
    ) -> Dict[str, any]:
        """
        Aggregate multiple predictions (e.g., from video frames).
        
        Args:
            predictions: List of individual predictions
            method: Aggregation method ("weighted", "average", "majority")
        
        Returns:
            Aggregated prediction dictionary
        """
        if not predictions:
            return {
                "verdict": "UNCERTAIN",
                "confidence": 0.0,
                "real_probability": 0.5,
                "fake_probability": 0.5,
                "explanation": "No valid predictions available"
            }
        
        # Remove error predictions
        valid_preds = [
            p for p in predictions 
            if p.get("verdict") not in ["ERROR", None] and "error" not in p
        ]
        
        if not valid_preds:
            return {
                "verdict": "UNCERTAIN",
                "confidence": 0.0,
                "real_probability": 0.5,
                "fake_probability": 0.5,
                "explanation": "No valid predictions available"
            }
        
        # Count verdicts
        verdict_counts = {"REAL": 0, "FAKE": 0, "UNCERTAIN": 0}
        for pred in valid_preds:
            verdict = pred.get("verdict", "UNCERTAIN")
            if verdict in verdict_counts:
                verdict_counts[verdict] += 1
        
        # Aggregate probabilities
        if method == "weighted":
            # Weight by confidence
            confidences = [p.get("confidence", 0.0) for p in valid_preds]
            total_conf = sum(confidences)
            
            if total_conf > 0:
                weights = [c / total_conf for c in confidences]
                avg_real = sum(p.get("real_probability", 0.5) * w 
                             for p, w in zip(valid_preds, weights))
                avg_fake = sum(p.get("fake_probability", 0.5) * w 
                             for p, w in zip(valid_preds, weights))
                avg_confidence = sum(p.get("confidence", 0.0) * w 
                                    for p, w in zip(valid_preds, weights))
            else:
                avg_real = np.mean([p.get("real_probability", 0.5) for p in valid_preds])
                avg_fake = np.mean([p.get("fake_probability", 0.5) for p in valid_preds])
                avg_confidence = np.mean([p.get("confidence", 0.0) for p in valid_preds])
        else:
            # Simple average
            avg_real = np.mean([p.get("real_probability", 0.5) for p in valid_preds])
            avg_fake = np.mean([p.get("fake_probability", 0.5) for p in valid_preds])
            avg_confidence = np.mean([p.get("confidence", 0.0) for p in valid_preds])
        
        # Determine final verdict
        score_diff = abs(avg_real - avg_fake)
        max_score = max(avg_real, avg_fake)
        
        # Majority vote for verdict
        majority_verdict = max(verdict_counts, key=verdict_counts.get)
        
        # But also check confidence thresholds
        if score_diff < self.uncertain_threshold or max_score < self.min_confidence:
            final_verdict = "UNCERTAIN"
        elif majority_verdict == "UNCERTAIN" and verdict_counts["UNCERTAIN"] > len(valid_preds) / 2:
            final_verdict = "UNCERTAIN"
        else:
            # Use majority vote, but prefer REAL/FAKE over UNCERTAIN if close
            if verdict_counts["REAL"] > verdict_counts["FAKE"]:
                final_verdict = "REAL"
            elif verdict_counts["FAKE"] > verdict_counts["REAL"]:
                final_verdict = "FAKE"
            else:
                # Tie - use probability
                final_verdict = "FAKE" if avg_fake > avg_real else "REAL"
        
        explanation = (
            f"Aggregated {len(valid_preds)} predictions: "
            f"{verdict_counts['REAL']} REAL, {verdict_counts['FAKE']} FAKE, "
            f"{verdict_counts['UNCERTAIN']} UNCERTAIN. "
            f"Final confidence: {avg_confidence:.2%}"
        )
        
        return {
            "verdict": final_verdict,
            "confidence": float(avg_confidence),
            "real_probability": float(avg_real),
            "fake_probability": float(avg_fake),
            "explanation": explanation,
            "prediction_count": len(valid_preds),
            "verdict_distribution": verdict_counts
        }
