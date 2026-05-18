# Hybrid Deepfake Detection Pipeline

## Overview

This implementation uses a **hybrid pipeline** combining three different deep learning models for robust deepfake detection:

1. **ConvNeXt Deepfake Model** (Primary Classifier) - Weight: 50%
2. **Xception Model** (Secondary Verification) - Weight: 30%
3. **CLIP ViT-L/14** (Semantic Consistency) - Weight: 20%

## Architecture

### Model Components

#### 1. ConvNeXt (Primary)
- **Purpose**: Primary deepfake classification
- **Model**: `prithivMLmods/deepfake-detector-model-v1` (or timm ConvNeXt fallback)
- **Input**: Face-cropped images (224x224)
- **Output**: Real/Fake probability scores

#### 2. Xception (Verification)
- **Purpose**: Secondary verification and cross-validation
- **Model**: Xception from `timm` library
- **Input**: Face-cropped images (299x299)
- **Output**: Real/Fake probability scores

#### 3. CLIP ViT-L/14 (Semantic Consistency)
- **Purpose**: Semantic consistency checking using vision-language understanding
- **Model**: `openai/clip-vit-large-patch14`
- **Input**: Face-cropped images
- **Method**: Compares image features against text prompts:
  - Real prompts: "a real authentic photograph of a person", "a genuine unaltered photo"
  - Fake prompts: "a manipulated deepfake image", "an AI-generated fake photo"
- **Output**: Real/Fake probability scores based on semantic similarity

### Processing Pipeline

1. **Face Detection & Cropping**
   - Uses MediaPipe for face detection
   - Extracts face regions with padding (10%)
   - Processes each face crop independently

2. **Frame-wise Analysis (Videos)**
   - Extracts frames at regular intervals
   - Analyzes each frame independently
   - Aggregates results across frames

3. **Model Inference**
   - All three models process the same face crop
   - Each model returns independent predictions

4. **Weighted Ensemble Voting**
   - Combines predictions using weighted average:
     - ConvNeXt: 50% weight
     - Xception: 30% weight
     - CLIP: 20% weight
   - Normalizes weights if any model fails to load

5. **Uncertainty Detection**
   - Marks prediction as **UNCERTAIN** if:
     - Score difference < 15% (conflicting predictions)
     - Maximum confidence < 60% (low confidence)
   - Returns **REAL** or **FAKE** only when confident

## Output Format

### Verdict Types
- **REAL**: Models indicate authenticity with sufficient confidence
- **FAKE**: Models indicate manipulation with sufficient confidence
- **UNCERTAIN**: Conflicting predictions or low confidence

### Response Structure
```json
{
  "verdict": "REAL" | "FAKE" | "UNCERTAIN",
  "confidence": 0.0-1.0,
  "real_probability": 0.0-1.0,
  "fake_probability": 0.0-1.0,
  "explanation": "Brief explanation of the result",
  "model_predictions": {
    "convnext": {
      "real": 0.0-1.0,
      "fake": 0.0-1.0,
      "confidence": 0.0-1.0
    },
    "xception": { ... },
    "clip": { ... }
  },
  "ensemble_weights": {
    "convnext": 0.5,
    "xception": 0.3,
    "clip": 0.2
  }
}
```

## Key Features

### 1. Face-Cropped Inputs
- Focuses analysis on facial regions where deepfake artifacts are most visible
- Improves detection accuracy by reducing background noise

### 2. Frame-wise Video Analysis
- Extracts and analyzes multiple frames from videos
- Aggregates predictions using weighted voting
- Provides temporal consistency analysis

### 3. Weighted Ensemble Voting
- Combines multiple model predictions intelligently
- Adapts weights if models fail to load
- Reduces false positives/negatives through consensus

### 4. Uncertainty Handling
- Acknowledges limitations of detection systems
- Returns UNCERTAIN when confidence is low
- Prevents false certainty claims

### 5. Semantic Consistency (CLIP)
- Uses vision-language understanding to detect semantic inconsistencies
- Complements traditional classification approaches
- Helps identify subtle manipulation patterns

## Configuration

### Model Weights
Default weights can be adjusted in `HybridDeepfakeDetector.__init__()`:
```python
self.weights = {
    'convnext': 0.5,  # Primary model
    'xception': 0.3,   # Verification
    'clip': 0.2        # Semantic consistency
}
```

### Confidence Thresholds
```python
self.uncertain_threshold = 0.15  # 15% difference threshold
self.min_confidence = 0.6         # 60% minimum confidence
```

## Usage

### Image Analysis
```python
from models.hybrid_detector import HybridDeepfakeDetector
import cv2

detector = HybridDeepfakeDetector()
image = cv2.imread("image.jpg")
result = detector.predict(image)

print(f"Verdict: {result['verdict']}")
print(f"Confidence: {result['confidence']:.2%}")
print(f"Explanation: {result['explanation']}")
```

### Video Analysis
```python
# Frames are extracted and analyzed individually
# Results are aggregated automatically
predictions = detector.batch_predict(frame_images)
aggregated = detector.aggregate_predictions(predictions)
```

## API Endpoints

### POST `/analyze/image`
Analyzes a single image using the hybrid pipeline.

### POST `/analyze/video`
Analyzes a video by extracting frames and running frame-wise analysis.

Both endpoints return:
- Verdict (REAL/FAKE/UNCERTAIN)
- Confidence score
- Probabilities
- Explanation
- Per-model predictions
- Recommendation

## Limitations

1. **No Absolute Certainty**: The system explicitly avoids claiming absolute certainty
2. **Model Dependencies**: Requires all three models to be downloaded (large files)
3. **Computational Cost**: Running three models increases inference time
4. **Face Detection Required**: Works best with clear face regions
5. **Training Data Bias**: Models may have biases based on training data

## Best Practices

1. **Use Face-Cropped Inputs**: Always detect and crop faces before analysis
2. **Analyze Multiple Frames**: For videos, analyze multiple frames for better accuracy
3. **Interpret UNCERTAIN Results**: Don't ignore UNCERTAIN verdicts - they indicate genuine uncertainty
4. **Consider Context**: Combine automated detection with human verification for critical decisions
5. **Monitor Model Performance**: Track accuracy and adjust weights if needed

## Technical Notes

- Models are loaded once at startup for efficiency
- Face detection uses MediaPipe (fast and accurate)
- Frame extraction uses OpenCV for video processing
- All models run on the same device (CPU/GPU) as configured
- Batch processing is supported for multiple face crops
