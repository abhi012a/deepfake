# Quick Start Guide

Get the Deepfake Detection Application running in 5 minutes.

## 🚀 One-Command Setup (Windows)

```bash
setup.bat
```

Then start the servers:
```bash
cd backend
python main.py
```

In another terminal:
```bash
cd frontend
python -m http.server 8000
```

Visit: http://localhost:8000

---

## 🚀 One-Command Setup (Linux/macOS)

```bash
chmod +x setup.sh
./setup.sh
```

Then start the servers:
```bash
cd backend
python main.py
```

In another terminal:
```bash
cd frontend
python -m http.server 8000
```

Visit: http://localhost:8000

---

## ⚙️ Manual Setup

### Step 1: Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
cd ..
```

### Step 2: Start Backend
```bash
cd backend
python main.py
```

### Step 3: Start Frontend (New Terminal)
```bash
cd frontend
python -m http.server 8000
```

### Step 4: Open Browser
Visit: http://localhost:8000

---

## 🧪 Test the API

### Test with cURL
```bash
# Test health
curl http://localhost:8000/health

# Analyze image
curl -X POST http://localhost:8000/analyze/image \
  -F "file=@test_image.jpg"
```

### Test with Python
```bash
python test_client.py
```

---

## ✅ Verify Everything Works

1. **Backend running?**
   - Terminal shows: `INFO:     Application startup complete`
   - URL http://localhost:8000/health returns JSON

2. **Frontend running?**
   - Browser shows: Deepfake Detection UI
   - Upload button is visible

3. **Models loaded?**
   - Backend logs show: `Models loaded successfully`
   - Upload triggers file analysis

---

## 📚 Full Documentation

- [README.md](README.md) - Complete documentation
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API reference
- [DEPLOYMENT.md](DEPLOYMENT.md) - Production deployment

---

## 🐛 Troubleshooting

**Issue: "Models not loaded"**
- Check backend logs
- Restart backend: `python main.py`

**Issue: Connection refused on localhost:8000**
- Is backend running? See Step 2 above
- Try different port if 8000 busy

**Issue: CORS errors in browser**
- Ensure frontend is at http://localhost:8000
- Check backend is running at http://localhost:8000

**Issue: FFmpeg not found**
- Install: `pip install ffmpeg-python`
- Or download from https://ffmpeg.org/download.html

---

## 📁 Project Structure

```
deepfake/
├── backend/          # Python FastAPI server
├── frontend/         # Web UI
├── uploads/          # Temp file storage
├── test_client.py    # Example Python client
├── setup.bat         # Windows setup
├── setup.sh          # Linux/macOS setup
└── README.md         # Full documentation
```

---

## 🎯 Features to Try

1. **Upload Image**
   - Click upload area
   - Select .jpg, .png, .bmp, or .gif
   - See results with confidence score

2. **Upload Video**
   - Select video type (radio button)
   - Upload .mp4, .avi, .mov, .mkv
   - Get frame-by-frame analysis

3. **View Confidence Scores**
   - Real/Fake probability bars
   - Per-face predictions
   - Temporal consistency (videos)

4. **Download Report**
   - Results saved as JSON
   - Share analysis results

---

## 🔑 Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/health` | GET | Detailed status |
| `/analyze/image` | POST | Analyze image |
| `/analyze/video` | POST | Analyze video |

---

## 💡 Next Steps

1. ✅ Get it running (this guide)
2. 📖 Read [README.md](README.md) for full features
3. 🔌 Review [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
4. 🚀 Deploy with [DEPLOYMENT.md](DEPLOYMENT.md)
5. 🧪 Integrate with your app using [test_client.py](test_client.py)

---

Need help? See full documentation in README.md
