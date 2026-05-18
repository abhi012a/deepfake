"""
Configuration settings for the deepfake detection application.
"""
import os
from pathlib import Path

# Application Configuration
APP_NAME = "Deepfake Detection API"
APP_VERSION = "1.0.0"
DEBUG = True

# Directory Configuration
BASE_DIR = Path(__file__).parent.parent
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
TEMP_DIR = os.path.join(UPLOAD_DIR, "temp")
MODELS_DIR = os.path.join(BASE_DIR, "models", "pretrained")

# Create directories if they don't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Model Configuration
MODEL_NAME = "prithivMLmods/deepfake-detector-model-v1"  # Hugging Face deepfake detection model
MODEL_DEVICE = "cpu"  # Use "cuda" for GPU
CONFIDENCE_THRESHOLD = 0.5

# Media Processing
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv"}
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}
MAX_FRAMES_TO_PROCESS = 30  # Limit frames for performance

# Face Detection
MIN_FACE_SIZE = 20  # Minimum face size in pixels
FACE_CONFIDENCE_THRESHOLD = 0.5

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
CORS_ORIGINS = ["http://localhost:3000", "http://localhost:8000", "*"]

# Inference Configuration
BATCH_SIZE = 8
INPUT_SIZE = (224, 224)  # Model input size
INFERENCE_TIMEOUT = 300  # 5 minutes timeout

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = os.path.join(BASE_DIR, "deepfake_detection.log")

# Confidence Thresholds for classification
REAL_THRESHOLD = 0.3
FAKE_THRESHOLD = 0.7
