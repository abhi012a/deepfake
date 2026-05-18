# Deepfake Detection App - Quick Start Guide

## 🚀 Starting the Application

### 1. Start Backend API
```bash
cd C:\Users\siddh\Desktop\deepfake
python run_backend.py
```
Backend runs on: **http://localhost:8000**

### 2. Start Frontend Server
```bash
cd C:\Users\siddh\Desktop\deepfake\frontend
python -m http.server 8001
```
Frontend runs on: **http://localhost:8001**

### 3. Open in Browser
Visit: **http://localhost:8001**

## 📊 Available Tabs

### 📊 Analysis Tab (Main)
- Upload image or video files
- Real-time analysis with progress indicator
- Detailed results with confidence scores
- Per-face predictions
- Download analysis report

### 📜 History Tab
- View all previous analyses
- Timestamps and filenames
- Verdict and confidence scores
- Click to reload and view details
- Clear history option

### 📈 Statistics Tab
- Total analyses count
- Number of deepfakes detected
- Detection rate percentage
- Average confidence score
- Real-time updates

### ⚙️ Settings Tab
- Auto scroll to results
- Show/hide detailed analysis
- Enable/disable history storage
- All settings auto-save

### ❓ Help Tab
- How to use guide
- Understanding results
- Supported file formats
- FAQ and tips

## 🌙 Dark Mode
Click the moon icon (🌙) in the top-right to toggle dark mode
- Preference automatically saved
- Icon changes to sun (☀️) in dark mode

## 📁 File Requirements

### Supported Formats
- **Images**: JPG, PNG, BMP, GIF
- **Videos**: MP4, AVI, MOV, MKV

### Size Limits
- **Maximum**: 100 MB per file
- **Recommended**: < 50 MB for faster processing

## 💾 Data Storage

### Automatically Saved (Browser LocalStorage)
- Analysis history (last 50 analyses)
- User settings
- Dark mode preference

### Not Stored
- Uploaded files
- Analysis data on backend
- Temporary files

## 📊 Understanding Results

### Verdict
- **✅ REAL**: Media appears authentic
- **❌ FAKE**: Media appears synthetic/manipulated
- **❓ UNKNOWN**: Inconclusive result

### Confidence Score
- Ranges from 0% to 100%
- Higher = more confident in the verdict
- 90%+ = High confidence
- 70-90% = Medium confidence
- <70% = Lower confidence

### Real/Fake Scores
- Two complementary probabilities
- Always add up to ~100%
- Real Score high → Likely authentic
- Fake Score high → Likely manipulated

### Face Count
- Number of faces detected in media
- Helpful for identifying manipulation
- Per-face predictions show individual scores

## 🔍 Analysis Tips

1. **Best Results**
   - High-quality source images/videos
   - Clear, well-lit media
   - Multiple face images get per-face analysis

2. **Limitations**
   - No detection is 100% accurate
   - Always verify with additional sources
   - Professional analysis recommended for critical decisions

3. **Common Cases**
   - **High Real Score**: Likely authentic
   - **High Fake Score**: Likely AI-generated
   - **Balanced Scores**: Inconclusive - get second opinion

## 💾 Exporting Data

### Download Report
1. After analysis completes
2. Click "📥 Download Report" button
3. JSON file with full analysis data
4. Can be opened with text editor or imported to tools

### History Export
- Currently shows in History tab
- Can be manually copied from browser DevTools
- Future versions may add CSV export

## 🐛 Troubleshooting

### Backend Not Responding
```
Error: Cannot connect to backend API
Solution: 
1. Check if backend is running on port 8000
2. Run: python run_backend.py
3. Verify no firewall is blocking localhost:8000
```

### Files Not Uploading
```
Error: File too large
Solution:
- Maximum file size is 100MB
- Compress or reduce file size
- Try a different file format
```

### Settings Not Persisting
```
Error: Settings not saved after reload
Solution:
- Check if localStorage is enabled
- Clear browser cache
- Disable privacy/incognito mode
```

### Dark Mode Not Working
```
Error: Dark mode toggle not responding
Solution:
- Check browser console for errors
- Try clearing cache
- Reload page (Ctrl+R)
```

## 🔗 API Endpoints

### Health Check
```
GET http://localhost:8000/health
Response: {"status":"healthy","model_loaded":true}
```

### Image Analysis
```
POST http://localhost:8000/analyze/image
Body: FormData with 'file' field
Response: {
  "verdict": "REAL|FAKE",
  "confidence": 0.95,
  "analysis": { /* detailed analysis */ }
}
```

## 📈 Performance Notes

- **First Analysis**: ~2-3 seconds (model initialization)
- **Subsequent**: ~1-2 seconds per analysis
- **History Load**: Instant (from localStorage)
- **Stats Update**: Real-time
- **File Upload**: Depends on file size

## 🔐 Privacy & Security

- ✅ No data sent to external services
- ✅ All history stored locally only
- ✅ No account/login required
- ✅ HTTPS recommended for production
- ✅ Settings per-browser (not synced)

## 📞 Support Information

### Browser DevTools
Press F12 to open developer console for debugging

### Error Codes
- 400: Invalid file format
- 413: File too large
- 500: Server error (check backend logs)
- Network Error: Backend not running

## 🎯 Next Steps

1. **Start analyzing**: Upload your first file
2. **Check history**: View previous results
3. **Review stats**: See your detection trends
4. **Configure settings**: Adjust preferences
5. **Read help**: Learn more details

---

**Happy deepfake detecting!** 🔍✨
