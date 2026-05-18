#!/usr/bin/env python3
"""
Example script demonstrating how to use the Deepfake Detection API.
This script shows various use cases and integration patterns.
"""

import requests
import json
import time
from pathlib import Path
from typing import Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000"
TIMEOUT = 300  # 5 minutes


class DeepfakeAnalyzerClient:
    """Client for interacting with the Deepfake Detection API."""

    def __init__(self, base_url: str = API_BASE_URL, timeout: int = TIMEOUT):
        """
        Initialize the API client.

        Args:
            base_url: Base URL of the API
            timeout: Request timeout in seconds
        """
        self.base_url = base_url
        self.timeout = timeout

    def check_health(self) -> Dict[str, Any]:
        """
        Check API health status.

        Returns:
            Health status dictionary
        """
        try:
            response = requests.get(
                f"{self.base_url}/health",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ Health check failed: {str(e)}")
            return {"status": "error", "message": str(e)}

    def analyze_image(self, image_path: str) -> Dict[str, Any]:
        """
        Analyze an image for deepfakes.

        Args:
            image_path: Path to the image file

        Returns:
            Analysis result dictionary
        """
        image_file = Path(image_path)
        if not image_file.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")

        print(f"\n📷 Analyzing image: {image_path}")
        print(f"   Size: {image_file.stat().st_size / 1024 / 1024:.2f} MB")

        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f"{self.base_url}/analyze/image",
                    files=files,
                    timeout=self.timeout
                )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.Timeout:
            print(f"❌ Request timeout after {self.timeout}s")
            return {"error": "timeout"}
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to API at {self.base_url}")
            print("   Make sure the backend server is running")
            return {"error": "connection_failed"}
        except Exception as e:
            print(f"❌ Analysis failed: {str(e)}")
            return {"error": str(e)}

    def analyze_video(self, video_path: str) -> Dict[str, Any]:
        """
        Analyze a video for deepfakes.

        Args:
            video_path: Path to the video file

        Returns:
            Analysis result dictionary
        """
        video_file = Path(video_path)
        if not video_file.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        print(f"\n🎥 Analyzing video: {video_path}")
        print(f"   Size: {video_file.stat().st_size / 1024 / 1024:.2f} MB")

        try:
            with open(video_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f"{self.base_url}/analyze/video",
                    files=files,
                    timeout=self.timeout
                )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.Timeout:
            print(f"❌ Request timeout after {self.timeout}s")
            return {"error": "timeout"}
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to API at {self.base_url}")
            return {"error": "connection_failed"}
        except Exception as e:
            print(f"❌ Analysis failed: {str(e)}")
            return {"error": str(e)}

    def display_image_results(self, result: Dict[str, Any]) -> None:
        """Display image analysis results in a readable format."""
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return

        print("\n" + "="*60)
        print("📊 IMAGE ANALYSIS RESULTS")
        print("="*60)

        # Verdict
        verdict = result.get("verdict", "UNKNOWN")
        confidence = result.get("confidence", 0)
        emoji = "✅" if verdict == "REAL" else "⚠️"

        print(f"\n{emoji} VERDICT: {verdict}")
        print(f"   Confidence: {confidence*100:.1f}%")

        # Probabilities
        print(f"\n📈 Probabilities:")
        print(f"   Real: {result.get('real_probability', 0)*100:.1f}%")
        print(f"   Fake: {result.get('fake_probability', 0)*100:.1f}%")

        # Face Detection
        print(f"\n👤 Face Detection:")
        print(f"   Faces detected: {result.get('faces_detected', 0)}")

        if result.get('analysis'):
            analysis = result['analysis']
            print(f"   Average confidence: {analysis.get('average_face_confidence', 0)*100:.1f}%")
            print(f"   Artifacts: {analysis.get('facial_artifacts', 'N/A')}")

        # Recommendation
        print(f"\n💡 Recommendation:")
        print(f"   {result.get('recommendation', 'N/A')}")

        print("="*60 + "\n")

    def display_video_results(self, result: Dict[str, Any]) -> None:
        """Display video analysis results in a readable format."""
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return

        print("\n" + "="*60)
        print("📊 VIDEO ANALYSIS RESULTS")
        print("="*60)

        # Verdict
        verdict = result.get("verdict", "UNKNOWN")
        confidence = result.get("confidence", 0)
        emoji = "✅" if verdict == "REAL" else "⚠️"

        print(f"\n{emoji} VERDICT: {verdict}")
        print(f"   Confidence: {confidence*100:.1f}%")

        # Probabilities
        print(f"\n📈 Probabilities:")
        print(f"   Real: {result.get('real_probability', 0)*100:.1f}%")
        print(f"   Fake: {result.get('fake_probability', 0)*100:.1f}%")

        # Video Metadata
        if result.get('video_metadata'):
            metadata = result['video_metadata']
            print(f"\n🎬 Video Information:")
            print(f"   Duration: {metadata.get('duration_seconds', 0)}s")
            print(f"   Total frames: {metadata.get('total_frames', 0)}")
            print(f"   FPS: {metadata.get('fps', 0):.1f}")
            print(f"   Resolution: {metadata.get('width')}x{metadata.get('height')}")
            print(f"   Analyzed: {metadata.get('analyzed_frames', 0)}/{metadata.get('total_frames', 0)} frames")

        # Temporal Analysis
        if result.get('temporal_analysis'):
            temporal = result['temporal_analysis']
            print(f"\n⏱️  Temporal Analysis:")
            print(f"   Consistency: {temporal.get('consistency_score', 0)*100:.1f}%")
            print(f"   Rating: {temporal.get('consistency_rating', 'N/A')}")
            print(f"   Interpretation: {temporal.get('interpretation', 'N/A')}")

        # Summary
        if result.get('analysis'):
            analysis = result['analysis']
            print(f"\n📊 Summary:")
            print(f"   Total faces: {analysis.get('total_faces_detected', 0)}")
            print(f"   Flagged frames: {analysis.get('fake_frame_count', 0)}")

        # Recommendation
        print(f"\n💡 Recommendation:")
        print(f"   {result.get('recommendation', 'N/A')}")

        print("="*60 + "\n")

    def save_results(self, result: Dict[str, Any], output_path: str) -> None:
        """
        Save analysis results to a JSON file.

        Args:
            result: Analysis result dictionary
            output_path: Path to save the JSON file
        """
        try:
            with open(output_path, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"✅ Results saved to: {output_path}")
        except Exception as e:
            print(f"❌ Failed to save results: {str(e)}")


def main():
    """Run example analysis."""
    print("\n" + "="*60)
    print("🔍 Deepfake Detection API - Client Example")
    print("="*60 + "\n")

    # Initialize client
    client = DeepfakeAnalyzerClient()

    # Check API health
    print("📌 Checking API health...")
    health = client.check_health()
    if health.get("status") == "healthy":
        print("✅ API is healthy and ready")
        print(f"   Model loaded: {health.get('model_loaded', False)}")
    else:
        print("❌ API is not healthy. Make sure the backend is running.")
        print("   Start it with: cd backend && python main.py")
        return

    # Example: Analyze image
    print("\n📌 Image Analysis Example:")
    print("   To analyze an image, use:")
    print("   result = client.analyze_image('path/to/image.jpg')")
    print("   client.display_image_results(result)")

    # Example: Analyze video
    print("\n📌 Video Analysis Example:")
    print("   To analyze a video, use:")
    print("   result = client.analyze_video('path/to/video.mp4')")
    print("   client.display_video_results(result)")

    # Example: Batch analysis
    print("\n📌 Batch Analysis Example:")
    print("""
    import glob
    image_files = glob.glob('images/*.jpg')
    results = {}
    for image_file in image_files:
        results[image_file] = client.analyze_image(image_file)
        time.sleep(1)  # Rate limiting
    """)

    print("\n" + "="*60)
    print("💡 Tips:")
    print("   - Image analysis usually takes 1-5 seconds")
    print("   - Video analysis depends on file size and frame count")
    print("   - Results include confidence scores and recommendations")
    print("   - Use save_results() to store results as JSON")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()

    # Uncomment below to test with actual files:
    # client = DeepfakeAnalyzerClient()
    # 
    # # Test image
    # result = client.analyze_image('test_image.jpg')
    # client.display_image_results(result)
    # client.save_results(result, 'image_result.json')
    # 
    # # Test video
    # result = client.analyze_video('test_video.mp4')
    # client.display_video_results(result)
    # client.save_results(result, 'video_result.json')
