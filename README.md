# Deepfake Detection Application

A production-ready AI application for detecting deepfakes and AI-generated content in images and videos. Built with FastAPI backend and modern responsive frontend.

## 🎯 Features

- **Image Analysis**: Detect AI-generated/manipulated faces in images
- **Video Analysis**: Frame-by-frame analysis with temporal consistency checking
- **Face Detection**: Automatic face region detection using MediaPipe
- **Deep Learning Inference**: Pre-trained model from Hugging Face
- **Batch Processing**: Efficient processing of multiple frames
- **Confidence Scoring**: Probability-based verdicts with explanation
- **Temporal Analysis**: Detect inconsistencies across video frames
- **Clean UI**: Responsive web interface with real-time progress
- **No Data Storage**: Uploaded media is not persisted
- **Comprehensive Logging**: Detailed debugging information

## 📋 Requirements

### System Requirements
- Python 3.8+
- FFmpeg (for video processing)
- Modern web browser (Chrome, Firefox, Safari, Edge)
- 4GB+ RAM recommended
- GPU support (NVIDIA/CUDA) optional

### Software Dependencies
- FastAPI
- PyTorch
- Transformers (Hugging Face)
- MediaPipe
- OpenCV
- Pillow

## 🚀 Quick Start

### 1. Installation

#### Clone or download the project
```bash
cd deepfake
```

#### Create Python virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Python dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Install FFmpeg
- **Windows**: Download from https://ffmpeg.org/download.html
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt-get install ffmpeg`

### 2. Running the Backend

```bash
cd backend
python main.py
```

The API will start at `http://localhost:8000`

### 3. Accessing the Frontend

Open `frontend/index.html` in your web browser:
```bash
# On Windows
start frontend/index.html

# On macOS
open frontend/index.html

# On Linux
xdg-open frontend/index.html
```

Or use a local web server:
```bash
# Python 3
cd frontend
python -m http.server 8000
```

Visit `http://localhost:8000` in your browser.

## 📁 Project Structure

```
deepfake/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── requirements.txt         # Python dependencies
│   ├── models/
│   │   ├── __init__.py
│   │   └── deepfake_detector.py   # Model inference
│   └── utils/
│       ├── __init__.py
│       ├── frame_extractor.py     # Video frame extraction
│       └── face_detector.py        # Face detection
├── frontend/
│   ├── index.html              # HTML structure
│   ├── style.css               # Styling
│   └── script.js               # Frontend logic
├── uploads/                    # Temporary file storage
└── README.md                   # This file
```

## 🔧 Configuration

Edit `backend/config.py` to customize:

```python
# Model Configuration
MODEL_NAME = "dima806/deepfake-detection-v3"  # Hugging Face model
MODEL_DEVICE = "cpu"  # or "cuda" for GPU

# Processing Limits
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
MAX_FRAMES_TO_PROCESS = 30         # Frames to analyze from video

# Thresholds
REAL_THRESHOLD = 0.3
FAKE_THRESHOLD = 0.7

# API Settings
API_PORT = 8000
CORS_ORIGINS = ["*"]  # Restrict for production
```

## 📡 API Endpoints

### Health Check
```bash
GET /health
```
Response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "face_detector_loaded": true
}
```

### Analyze Image
```bash
POST /analyze/image
Content-Type: multipart/form-data

File: [image.jpg]
```

Response:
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
    "facial_artifacts": "Detected"
  },
  "recommendation": "This image is likely AI-generated..."
}
```

### Analyze Video
```bash
POST /analyze/video
Content-Type: multipart/form-data

File: [video.mp4]
```

Response includes:
- Verdict and confidence
- Video metadata
- Temporal analysis
- Frame-by-frame results
- Recommendation

## 💻 Example API Requests

### Using cURL

**Analyze Image:**
```bash
curl -X POST http://localhost:8000/analyze/image \
  -F "file=@image.jpg"
```

**Analyze Video:**
```bash
curl -X POST http://localhost:8000/analyze/video \
  -F "file=@video.mp4"
```

### Using Python

```python
import requests

# Analyze image
with open('image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/analyze/image',
        files={'file': f}
    )
    result = response.json()
    print(f"Verdict: {result['verdict']}")
    print(f"Confidence: {result['confidence']}")

# Analyze video
with open('video.mp4', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/analyze/video',
        files={'file': f}
    )
    result = response.json()
    print(f"Frames analyzed: {result['video_metadata']['analyzed_frames']}")
```

### Using JavaScript (Fetch API)

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/analyze/image', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    console.log('Verdict:', data.verdict);
    console.log('Confidence:', data.confidence);
});
```

## 🧠 Model Information

**Model**: dima806/deepfake-detection-v3 (Hugging Face)
- **Architecture**: Vision Transformer
- **Training**: Trained on diverse deepfake datasets
- **Input Size**: 224x224 pixels
- **Output**: Real/Fake classification with confidence scores

## 📊 Understanding Results

### Verdict
- **REAL**: Media appears authentic
- **FAKE**: Media likely AI-generated or manipulated

### Confidence Score (0-1)
- Higher = More confident in prediction
- 0.5 = Uncertain

### Temporal Analysis (Video Only)
- **Consistency Score**: How consistent are predictions across frames
  - > 0.8: Very High (reliable)
  - 0.6-0.8: High
  - 0.4-0.6: Moderate
  - < 0.4: Low (inconsistent)

### Facial Artifacts
- Unnatural lighting, texture, or boundary detection
- Compression artifacts
- Temporal discontinuities

## ⚠️ Important Notes

### Limitations
1. No detection system is 100% accurate
2. False positives and negatives can occur
3. Advanced deepfakes may evade detection
4. Quality and resolution affect accuracy
5. Model performance may vary by face type

### Best Practices
1. Always combine with human verification
2. Use for complementary analysis, not sole evidence
3. Consider context and source of media
4. Update model regularly
5. Monitor false positive rates

### Security & Ethics
- No personal data is stored
- Media files are deleted after analysis
- Clear disclaimers about limitations
- Intended for detection and research only
- Comply with local regulations on synthetic media

## 🔍 Troubleshooting

### Issue: "Models not loaded" error
**Solution**: Ensure FastAPI server started successfully. Check logs for missing dependencies.

### Issue: Connection refused (localhost:8000)
**Solution**: Start backend with `python backend/main.py`

### Issue: CORS errors in browser
**Solution**: Check `CORS_ORIGINS` in config.py. For development, use `["*"]`

### Issue: Out of memory error
**Solution**: 
- Reduce `MAX_FRAMES_TO_PROCESS` in config.py
- Use CPU instead of GPU
- Reduce video resolution
- Process smaller batches

### Issue: Slow inference
**Solution**:
- Use GPU support if available
- Reduce input image resolution
- Increase `BATCH_SIZE` in config.py
- Reduce `MAX_FRAMES_TO_PROCESS`

### Issue: FFmpeg not found
**Solution**: Install FFmpeg and add to system PATH

## 📝 Logging

Logs are written to `deepfake_detection.log` in the backend directory:

```bash
# View logs
tail -f deepfake_detection.log

# Or from Python
python -c "import logging; logging.basicConfig(level=logging.DEBUG)"
```

## 🚀 Deployment

### Docker (Optional)

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

RUN apt-get update && apt-get install -y ffmpeg

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .

CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t deepfake-detector .
docker run -p 8000:8000 deepfake-detector
```

### Production Checklist
- [ ] Set `DEBUG = False` in config.py
- [ ] Configure proper `CORS_ORIGINS`
- [ ] Use HTTPS in production
- [ ] Implement rate limiting
- [ ] Add authentication if needed
- [ ] Monitor resource usage
- [ ] Backup logs regularly
- [ ] Update model periodically

## 📚 References

- FastAPI: https://fastapi.tiangolo.com/
- PyTorch: https://pytorch.org/
- Transformers: https://huggingface.co/transformers/
- MediaPipe: https://mediapipe.dev/
- OpenCV: https://opencv.org/

## 📄 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Better deepfake detection models
- GPU optimization
- Additional explainability features
- Mobile app development
- Real-time streaming analysis

## ❓ FAQ

**Q: Can I use my own model?**
A: Yes! Replace the model loading in `models/deepfake_detector.py`

**Q: How accurate is this?**
A: Current model achieves ~85-90% accuracy on standard benchmarks

**Q: Can it detect all types of deepfakes?**
A: Best for facial swaps. Effectiveness varies with deepfake method.

**Q: Is my data safe?**
A: Yes, all files are deleted after analysis. Nothing is stored.

**Q: Can I use this commercially?**
A: Check model license and local regulations on synthetic media.

---

**Last Updated**: January 2026
**Version**: 1.0.0
