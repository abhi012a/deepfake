"""
FastAPI backend for deepfake detection.
Provides REST API endpoints for image and video analysis.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
import os
import shutil
import time
import threading
import webbrowser
from pathlib import Path
from typing import Optional, Dict, Any
import uvicorn

from config import (
    APP_NAME, APP_VERSION, API_HOST, API_PORT, CORS_ORIGINS,
    UPLOAD_DIR, TEMP_DIR, MAX_FILE_SIZE, ALLOWED_VIDEO_EXTENSIONS,
    ALLOWED_IMAGE_EXTENSIONS, REAL_THRESHOLD, FAKE_THRESHOLD, BASE_DIR
)
from typing import Optional, Dict, Any

# We import heavy native libraries (cv2, numpy, torch) and local modules lazily
# inside startup or endpoint handlers so the app can start even if those native
# libraries aren't available on the host system. If an endpoint needs them and
# they are missing, it will return HTTP 503 with a clear message.

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="API for detecting deepfakes in images and videos"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instances (loaded once at startup)
deepfake_detector: Optional[Any] = None
face_detector: Optional[Any] = None


@app.on_event("startup")
async def startup_event():
    """Load models at application startup."""
    global deepfake_detector, face_detector
    # Try to load the deepfake detector, but don't prevent the app from
    # starting if native libraries (e.g. torch DLLs) are unavailable.
    logger.info("Attempting to load hybrid deepfake detection model...")
    try:
        # Import detector lazily to avoid importing heavy native libs at module import time
        from models.hybrid_detector import HybridDeepfakeDetector

        deepfake_detector = HybridDeepfakeDetector()
        logger.info("Hybrid deepfake detector loaded successfully")
    except Exception as e:
        logger.error(f"Could not load hybrid deepfake detector: {str(e)}")
        # Fallback to mock detector to allow analysis endpoints to function
        try:
            from models.mock_detector import MockHybridDetector

            deepfake_detector = MockHybridDetector()
            logger.info("Using MockHybridDetector as fallback")
        except Exception as e2:
            logger.error(f"Failed to initialize mock detector: {e2}")
            deepfake_detector = None

    # Face detector is optional; don't fail startup when it cannot load.
    logger.info("Attempting to load face detection model (optional)...")
    try:
        # Use lazy importer to obtain FaceDetector class (handles fallback)
        _, _, _, FaceDetector = _import_cv2_np_and_utils()
        face_detector = FaceDetector()
        logger.info("Face detector loaded successfully")
    except Exception as e:
        logger.warning(f"Face detection model failed to load (optional): {str(e)}")
        face_detector = None

    logger.info(f"Startup complete. deepfake_detector_loaded={deepfake_detector is not None}, face_detector_loaded={face_detector is not None}")


def _import_cv2_np_and_utils():
    """Lazily import cv2, numpy, FrameExtractor and FaceDetector.

    Returns a tuple: (cv2, np, FrameExtractor, FaceDetector)
    Raises HTTPException(503) if any import fails.
    """
    try:
        import cv2
        import numpy as np
    except Exception as e:
        logger.error(f"Required native libs missing: {e}")
        raise HTTPException(status_code=503, detail=f"Native libraries missing: {e}")

    try:
        from utils.frame_extractor import FrameExtractor
        from utils.face_detector import FaceDetector
    except Exception as e:
        logger.error(f"Utility modules failed to import: {e}")
        raise HTTPException(status_code=503, detail=f"Utility modules missing: {e}")

    return cv2, np, FrameExtractor, FaceDetector


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup resources on shutdown."""
    logger.info("Shutting down application...")

# Frontend directory
frontend_dir = BASE_DIR / "frontend"

# Mount static files for frontend (must be before routes)
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

@app.get("/")
async def root():
    """Root endpoint - serves frontend if available, otherwise returns API info."""
    # Check if frontend exists
    if frontend_dir.exists():
        index_path = frontend_dir / "index.html"
        if index_path.exists():
            return FileResponse(
                str(index_path),
                media_type="text/html"
            )
    # Otherwise return API info
    return {
        "status": "online",
        "app": APP_NAME,
        "version": APP_VERSION,
        "message": "Deepfake Detection API is running"
    }

@app.get("/api")
async def api_root():
    """API root endpoint."""
    return {
        "status": "online",
        "app": APP_NAME,
        "version": APP_VERSION,
        "message": "Deepfake Detection API is running"
    }

# Serve frontend static files (CSS, JS)
if frontend_dir.exists():
    @app.get("/style.css")
    async def serve_css():
        """Serve CSS file."""
        file_path = frontend_dir / "style.css"
        if file_path.exists():
            return FileResponse(str(file_path), media_type="text/css")
        raise HTTPException(status_code=404, detail="CSS file not found")
    
    @app.get("/script.js")
    async def serve_js():
        """Serve JavaScript file."""
        file_path = frontend_dir / "script.js"
        if file_path.exists():
            return FileResponse(str(file_path), media_type="application/javascript")
        raise HTTPException(status_code=404, detail="JS file not found")

@app.get("/health")
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "model_loaded": deepfake_detector is not None,
        "face_detector_loaded": face_detector is not None,
        "timestamp": time.time()
    }


@app.post("/analyze/image")
async def analyze_image(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Analyze an image for deepfake detection.

    Parameters:
    - file: Image file (jpg, png, bmp, gif)

    Returns:
    - verdict: "REAL" or "FAKE"
    - confidence: Score from 0-1
    - analysis: Detailed analysis results
    """
    if deepfake_detector is None:
        raise HTTPException(status_code=503, detail="Models not loaded")

    # Lazy import native libs and util modules
    cv2, np, FrameExtractor, FaceDetector = _import_cv2_np_and_utils()

    # Validate file
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {ALLOWED_IMAGE_EXTENSIONS}"
        )

    # Check file size
    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large")

    temp_path = None
    try:
        # Save temporary file
        temp_path = os.path.join(UPLOAD_DIR, f"temp_{int(time.time())}_{file.filename}")
        with open(temp_path, "wb") as f:
            f.write(file_content)

        # Read image
        image = cv2.imread(temp_path)
        if image is None:
            raise ValueError("Could not read image file")

        # Detect faces if face_detector is available
        faces = []
        face_crops = []
        if face_detector is not None:
            try:
                faces = face_detector.detect_faces(image)
                if faces:
                    face_crops = face_detector.extract_face_crops(image, faces)
            except Exception as e:
                logger.warning(f"Face detection failed: {str(e)}")
        
        # Run predictions on the full image if no face crops, or on face crops if available
        if face_crops:
            predictions = deepfake_detector.batch_predict([crop[0] for crop in face_crops])
        else:
            # Run on full image if no faces detected
            predictions = deepfake_detector.batch_predict([image])

        # Aggregate predictions
        aggregated = deepfake_detector.aggregate_predictions(predictions)

        # Prepare response
        if faces:
            response = {
                "verdict": aggregated["verdict"],
                "confidence": aggregated["confidence"],
                "fake_probability": aggregated["fake_probability"],
                "real_probability": aggregated["real_probability"],
                "explanation": aggregated.get("explanation", ""),
                "faces_detected": len(faces),
                "analysis": {
                    "face_count": len(faces),
                        "average_face_confidence": float(np.mean([f.get("confidence", 0.5) for f in faces])) if faces else 0.0,
                    "face_sizes": [int(f.get("width", 0) * f.get("height", 0)) for f in faces],
                    "per_face_predictions": [
                        {
                            "face_id": i,
                            "verdict": pred.get("verdict", "UNCERTAIN"),
                            "real_probability": pred.get("real_probability", 0.5),
                            "fake_probability": pred.get("fake_probability", 0.5),
                            "confidence": pred.get("confidence", 0.0)
                        }
                        for i, pred in enumerate(predictions)
                    ],
                    "overall_prediction": aggregated["verdict"],
                    "facial_artifacts": "Detected" if aggregated["fake_probability"] > 0.5 else "Not detected",
                    "model_predictions": predictions[0].get("model_predictions", {}) if predictions else {}
                },
                "recommendation": _get_recommendation(aggregated["fake_probability"], aggregated["verdict"], is_video=False)
            }
        else:
            response = {
                "verdict": aggregated["verdict"],
                "confidence": aggregated["confidence"],
                "fake_probability": aggregated["fake_probability"],
                "real_probability": aggregated["real_probability"],
                "explanation": aggregated.get("explanation", ""),
                "faces_detected": 0,
                "analysis": {
                    "face_count": 0,
                    "average_face_confidence": 0.0,
                    "face_sizes": [],
                    "per_face_predictions": [],
                    "overall_prediction": aggregated["verdict"],
                    "image_fake_score": float(aggregated["fake_probability"]),
                    "image_real_score": float(aggregated["real_probability"]),
                    "analysis_note": "Analyzed full image for deepfake patterns",
                    "facial_artifacts": "N/A - No faces detected",
                    "model_predictions": predictions[0].get("model_predictions", {}) if predictions else {}
                },
                "recommendation": _get_recommendation(aggregated["fake_probability"], aggregated["verdict"], is_video=False)
            }

        logger.info(f"Image analysis completed: {response['verdict']}")
        return response

    except Exception as e:
        logger.error(f"Error analyzing image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Cleanup
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/analyze/video")
async def analyze_video(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Analyze a video for deepfake detection.

    Parameters:
    - file: Video file (mp4, avi, mov, mkv, flv, wmv)

    Returns:
    - verdict: "REAL" or "FAKE"
    - confidence: Score from 0-1
    - frame_analysis: Per-frame analysis results
    - temporal_analysis: Temporal consistency analysis
    """
    if deepfake_detector is None:
        raise HTTPException(status_code=503, detail="Models not loaded")

    # Validate file
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {ALLOWED_VIDEO_EXTENSIONS}"
        )

    # Check file size
    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large")

    temp_video = None
    extracted_frames = None

    try:
        # Save temporary video
        temp_video = os.path.join(UPLOAD_DIR, f"temp_{int(time.time())}_{file.filename}")
        with open(temp_video, "wb") as f:
            f.write(file_content)

        # Get video info
        video_info = FrameExtractor.get_video_info(temp_video)

        # Extract frames
        extracted_frames = FrameExtractor.extract_frames(temp_video)

        if not extracted_frames:
            raise ValueError("No frames could be extracted from video")

        # Analyze frames
        frame_results = []
        all_predictions = []

        for frame_path, frame_num in extracted_frames:
            try:
                # Read frame
                frame = cv2.imread(frame_path)
                if frame is None:
                    continue

                # Detect faces if available
                faces = []
                if face_detector is not None:
                    try:
                        faces = face_detector.detect_faces(frame)
                    except Exception as e:
                        logger.warning(f"Face detection failed for frame {frame_num}: {str(e)}")

                if faces:
                    # Extract and predict
                    face_crops = face_detector.extract_face_crops(frame, faces)
                    predictions = deepfake_detector.batch_predict([crop[0] for crop in face_crops])
                    all_predictions.extend(predictions)

                    # Store frame result
                    frame_result = {
                        "frame_number": frame_num,
                        "faces_detected": len(faces),
                        "average_face_confidence": np.mean([f["confidence"] for f in faces]),
                    }

                    # Add per-face predictions
                    for i, pred in enumerate(predictions):
                        frame_result[f"face_{i}_verdict"] = pred.get("verdict", "UNCERTAIN")
                        frame_result[f"face_{i}_fake_probability"] = pred.get("fake_probability", 0.5)
                        frame_result[f"face_{i}_real_probability"] = pred.get("real_probability", 0.5)
                        frame_result[f"face_{i}_confidence"] = pred.get("confidence", 0.0)

                    frame_results.append(frame_result)
                else:
                    # Analyze full frame if no faces detected
                    prediction = deepfake_detector.predict(frame)
                    all_predictions.append(prediction)
                    frame_results.append({
                        "frame_number": frame_num,
                        "faces_detected": 0,
                        "verdict": prediction.get("verdict", "UNCERTAIN"),
                        "fake_probability": prediction.get("fake_probability", 0.5),
                        "real_probability": prediction.get("real_probability", 0.5)
                    })

            except Exception as e:
                logger.warning(f"Error processing frame {frame_num}: {str(e)}")

        if not all_predictions:
            raise ValueError("Could not analyze any frames from video")

        # Aggregate predictions
        aggregated = deepfake_detector.aggregate_predictions(all_predictions)

        # Calculate temporal consistency
        fake_scores = [p.get("fake_probability", 0.5) for p in all_predictions if p.get("verdict") != "ERROR"]
        temporal_consistency = _calculate_temporal_consistency(fake_scores)

        # Prepare response
        response = {
            "verdict": aggregated["verdict"],
            "confidence": aggregated["confidence"],
            "fake_probability": aggregated["fake_probability"],
            "real_probability": aggregated["real_probability"],
            "explanation": aggregated.get("explanation", ""),
            "video_metadata": {
                "total_frames": video_info["total_frames"],
                "fps": video_info["fps"],
                "duration_seconds": video_info["duration_seconds"],
                "width": video_info["width"],
                "height": video_info["height"],
                "analyzed_frames": len(frame_results),
                "analysis_percentage": (len(frame_results) / video_info["total_frames"] * 100)
            },
            "temporal_analysis": {
                "consistency_score": temporal_consistency,
                "consistency_rating": _get_consistency_rating(temporal_consistency),
                "interpretation": "Consistent predictions across frames" if temporal_consistency > 0.7
                                 else "Varying predictions across frames"
            },
            "frame_analysis": frame_results,
            "analysis": {
                "total_faces_detected": sum(f.get("faces_detected", 0) for f in frame_results),
                "average_fake_score": aggregated["fake_probability"],
                "average_real_score": aggregated["real_probability"],
                "verdict_distribution": aggregated.get("verdict_distribution", {}),
                "fake_frame_count": sum(1 for f in frame_results if any(
                    f.get(f"face_{i}_verdict") == "FAKE" for i in range(10)
                )),
                "facial_artifacts": "Detected" if aggregated["fake_probability"] > FAKE_THRESHOLD else "Not detected"
            },
            "recommendation": _get_recommendation(aggregated["fake_probability"], aggregated["verdict"], is_video=True)
        }

        logger.info(f"Video analysis completed: {response['verdict']}")
        return response

    except Exception as e:
        logger.error(f"Error analyzing video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Cleanup
        if extracted_frames:
            FrameExtractor.cleanup_frames([f[0] for f in extracted_frames])

        if temp_video and os.path.exists(temp_video):
            os.remove(temp_video)


def _get_recommendation(fake_score: float, verdict: str, is_video: bool = False) -> str:
    """Generate a recommendation based on fake score and verdict."""
    media_type = "video" if is_video else "image"

    if verdict == "UNCERTAIN":
        return (
            f"Analysis of this {media_type} is uncertain. "
            f"Multiple models showed conflicting results or low confidence. "
            f"Recommend manual verification and additional analysis methods."
        )
    elif verdict == "FAKE" or fake_score > FAKE_THRESHOLD:
        return (
            f"This {media_type} is likely AI-generated or manipulated. "
            f"Multiple detection models indicate deepfake characteristics. "
            f"Recommend human verification before sharing or using."
        )
    elif fake_score > REAL_THRESHOLD:
        return (
            f"This {media_type} shows some signs of manipulation. "
            f"Recommend cautious handling and further verification."
        )
    else:
        return (
            f"This {media_type} appears to be authentic based on hybrid model analysis. "
            f"However, no detection system is 100% accurate. "
            f"Use judgment when making critical decisions."
        )


def _calculate_temporal_consistency(scores: list) -> float:
    """
    Calculate temporal consistency of predictions across frames.
    Returns a score from 0-1 (1 = perfectly consistent).
    """
    if len(scores) < 2:
        return 1.0

    # Calculate variance in predictions
    variance = np.var(scores)

    # Convert variance to consistency score (lower variance = higher consistency)
    consistency = max(0.0, 1.0 - variance)

    return float(consistency)


def _get_consistency_rating(score: float) -> str:
    """Get a human-readable consistency rating."""
    if score > 0.8:
        return "Very High"
    elif score > 0.6:
        return "High"
    elif score > 0.4:
        return "Moderate"
    else:
        return "Low"


def _open_browser(url: str, delay: float = 1.0) -> None:
    """Open the frontend in the default browser after a short delay."""
    def _target():
        opened = False
        try:
            opened = webbrowser.open_new_tab(url)
        except Exception:
            opened = False

        if not opened:
            try:
                if os.name == "nt":
                    os.startfile(url)
                elif os.name == "posix":
                    import subprocess
                    if shutil.which("xdg-open"):
                        subprocess.Popen(["xdg-open", url])
                    elif shutil.which("open"):
                        subprocess.Popen(["open", url])
                    else:
                        raise RuntimeError("No browser open command found")
                else:
                    raise RuntimeError("Unsupported OS for automatic browser launch")
            except Exception as exc:
                logger.warning(f"Unable to open browser automatically: {url} ({exc})")

    threading.Timer(delay, _target).start()


if __name__ == "__main__":
    browser_host = "localhost" if API_HOST == "0.0.0.0" else API_HOST
    app_url = f"http://{browser_host}:{API_PORT}"

    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    logger.info("Launching browser automatically")
    _open_browser(app_url)

    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        log_level="warning",
        access_log=False
    )
