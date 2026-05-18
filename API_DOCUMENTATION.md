# API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
No authentication required for development version. For production, implement JWT or API key authentication.

## Response Format
All responses are JSON formatted.

## Error Handling

### Error Response Format
```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes
- `200 OK`: Request successful
- `400 Bad Request`: Invalid file type or parameters
- `413 Payload Too Large`: File exceeds maximum size
- `500 Internal Server Error`: Server-side error during processing
- `503 Service Unavailable`: Models not loaded

## Endpoints

### 1. Health Check

**GET** `/`

Verify API is running.

**Response (200):**
```json
{
  "status": "online",
  "app": "Deepfake Detection API",
  "version": "1.0.0",
  "message": "Deepfake Detection API is running"
}
```

---

### 2. Detailed Health Check

**GET** `/health`

Get detailed system status including model loading status.

**Response (200):**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "face_detector_loaded": true,
  "timestamp": 1705779600.123
}
```

---

### 3. Analyze Image

**POST** `/analyze/image`

Detect deepfakes in a single image.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Parameter: `file` (required) - Image file

**Supported Formats:**
- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- GIF (.gif)

**Max File Size:** 100MB

**Example cURL:**
```bash
curl -X POST http://localhost:8000/analyze/image \
  -F "file=@image.jpg"
```

**Example Python:**
```python
import requests

with open('image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/analyze/image',
        files={'file': f}
    )
    result = response.json()
```

**Response (200):**
```json
{
  "verdict": "FAKE",
  "confidence": 0.92,
  "fake_probability": 0.92,
  "real_probability": 0.08,
  "faces_detected": 2,
  "analysis": {
    "face_count": 2,
    "average_face_confidence": 0.95,
    "face_sizes": [3600, 4225],
    "per_face_predictions": [
      {
        "face_id": 0,
        "real_score": 0.05,
        "fake_score": 0.95,
        "verdict": "FAKE"
      },
      {
        "face_id": 1,
        "real_score": 0.08,
        "fake_score": 0.92,
        "verdict": "FAKE"
      }
    ],
    "temporal_inconsistency": "N/A - Single image",
    "facial_artifacts": "Detected"
  },
  "recommendation": "This image is likely AI-generated or manipulated. Recommend human verification before sharing."
}
```

**Response Fields:**
- `verdict` (string): "REAL" or "FAKE"
- `confidence` (float): Overall confidence score (0-1)
- `fake_probability` (float): Probability of being fake (0-1)
- `real_probability` (float): Probability of being real (0-1)
- `faces_detected` (int): Number of faces found in image
- `analysis` (object): Detailed analysis results
  - `face_count` (int): Number of faces analyzed
  - `average_face_confidence` (float): Average face detection confidence
  - `face_sizes` (array): Dimensions of each detected face
  - `per_face_predictions` (array): Individual predictions per face
  - `facial_artifacts` (string): "Detected" or "Not detected"
- `recommendation` (string): Action recommendation

---

### 4. Analyze Video

**POST** `/analyze/video`

Detect deepfakes in a video file. Extracts frames and analyzes for consistency.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Parameter: `file` (required) - Video file

**Supported Formats:**
- MP4 (.mp4)
- AVI (.avi)
- MOV (.mov)
- MKV (.mkv)
- FLV (.flv)
- WMV (.wmv)

**Max File Size:** 100MB

**Example cURL:**
```bash
curl -X POST http://localhost:8000/analyze/video \
  -F "file=@video.mp4"
```

**Example Python:**
```python
import requests
import json

with open('video.mp4', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/analyze/video',
        files={'file': f}
    )
    result = response.json()
    print(json.dumps(result, indent=2))
```

**Response (200):**
```json
{
  "verdict": "FAKE",
  "confidence": 0.89,
  "fake_probability": 0.89,
  "real_probability": 0.11,
  "video_metadata": {
    "total_frames": 1500,
    "fps": 30,
    "duration_seconds": 50,
    "width": 1920,
    "height": 1080,
    "analyzed_frames": 30,
    "analysis_percentage": 2.0
  },
  "temporal_analysis": {
    "consistency_score": 0.85,
    "consistency_rating": "High",
    "interpretation": "Consistent predictions across frames"
  },
  "frame_analysis": [
    {
      "frame_number": 0,
      "faces_detected": 1,
      "average_face_confidence": 0.96,
      "face_0_verdict": "FAKE",
      "face_0_fake_score": 0.91
    },
    {
      "frame_number": 50,
      "faces_detected": 1,
      "average_face_confidence": 0.94,
      "face_0_verdict": "FAKE",
      "face_0_fake_score": 0.88
    }
  ],
  "analysis": {
    "total_faces_detected": 28,
    "average_fake_score": 0.89,
    "average_real_score": 0.11,
    "fake_frame_count": 27,
    "facial_artifacts": "Detected"
  },
  "recommendation": "This video is likely AI-generated or manipulated. Recommend human verification before sharing."
}
```

**Response Fields:**
- `verdict` (string): "REAL" or "FAKE"
- `confidence` (float): Overall confidence (0-1)
- `fake_probability` (float): Probability of being fake (0-1)
- `real_probability` (float): Probability of being real (0-1)
- `video_metadata` (object):
  - `total_frames` (int): Total frames in video
  - `fps` (float): Frames per second
  - `duration_seconds` (int): Video duration
  - `width` (int): Frame width
  - `height` (int): Frame height
  - `analyzed_frames` (int): Frames actually analyzed
  - `analysis_percentage` (float): % of frames analyzed
- `temporal_analysis` (object):
  - `consistency_score` (float): How consistent across frames (0-1)
  - `consistency_rating` (string): "Very High", "High", "Moderate", "Low"
  - `interpretation` (string): Human-readable interpretation
- `frame_analysis` (array): Per-frame results
- `analysis` (object): Aggregated statistics
- `recommendation` (string): Action recommendation

---

## Processing Times

Approximate processing times (on CPU, without GPU):

| Media Type | Size | Time |
|-----------|------|------|
| Small Image (1MP) | ~200KB | 1-2s |
| Medium Image (5MP) | ~1MB | 2-3s |
| Large Image (12MP) | ~3MB | 3-5s |
| Short Video (10s) | ~50MB | 15-30s |
| Medium Video (1min) | ~500MB | Too large* |

*Max file size is 100MB

---

## Rate Limiting

No rate limiting in development version. Add for production:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/analyze/image")
@limiter.limit("5/minute")
async def analyze_image(...):
    pass
```

---

## Integration Examples

### JavaScript/Fetch

```javascript
async function analyzeImage(file) {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch('http://localhost:8000/analyze/image', {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail);
    }

    const result = await response.json();
    console.log(`Verdict: ${result.verdict}`);
    console.log(`Confidence: ${(result.confidence * 100).toFixed(1)}%`);
    return result;

  } catch (error) {
    console.error('Analysis failed:', error);
  }
}

// Usage
const fileInput = document.getElementById('fileInput');
fileInput.addEventListener('change', (e) => {
  analyzeImage(e.target.files[0]);
});
```

### Python Requests

```python
import requests
import json

def analyze_image(image_path):
    """Analyze image for deepfakes"""
    with open(image_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(
            'http://localhost:8000/analyze/image',
            files=files
        )
    
    response.raise_for_status()
    return response.json()

def analyze_video(video_path):
    """Analyze video for deepfakes"""
    with open(video_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(
            'http://localhost:8000/analyze/video',
            files=files
        )
    
    response.raise_for_status()
    return response.json()

# Usage
if __name__ == '__main__':
    # Test image
    result = analyze_image('test_image.jpg')
    print(json.dumps(result, indent=2))
    
    # Test video
    result = analyze_video('test_video.mp4')
    print(json.dumps(result, indent=2))
```

### cURL Examples

**Analyze image with progress:**
```bash
curl -X POST http://localhost:8000/analyze/image \
  -F "file=@image.jpg" \
  --progress-bar | jq '.'
```

**Save response to file:**
```bash
curl -X POST http://localhost:8000/analyze/image \
  -F "file=@image.jpg" \
  > result.json
```

**Analyze with authentication (future):**
```bash
curl -X POST http://localhost:8000/analyze/image \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@image.jpg"
```

---

## Error Handling Guide

### File Type Error
```json
{
  "detail": "Invalid file type. Allowed: {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}"
}
```
**Solution**: Use supported file format

### File Size Error
```json
{
  "detail": "File too large"
}
```
**Solution**: Compress file or reduce resolution

### Model Not Loaded
```json
{
  "detail": "Models not loaded"
}
```
**Solution**: Restart backend server

### Processing Error
```json
{
  "detail": "Could not read image file"
}
```
**Solution**: Ensure file is valid and not corrupted

---

## Performance Tips

1. **Batch Processing**: Process multiple files sequentially
2. **Image Optimization**: Resize to 224x224 minimum
3. **GPU Acceleration**: Use CUDA for faster inference
4. **Caching**: Cache model after first load
5. **Streaming**: Use chunked uploads for large files

---

## Security Considerations

1. **Input Validation**: Files are validated before processing
2. **No Storage**: Files are not persisted
3. **Size Limits**: Maximum 100MB per request
4. **CORS**: Configure for specific origins in production
5. **Rate Limiting**: Implement for production

---

## Versioning

API Version: 1.0.0
Last Updated: January 2026

## Support

For issues or questions:
1. Check README.md
2. Review logs in deepfake_detection.log
3. Check GitHub issues (if applicable)
4. Contact development team
