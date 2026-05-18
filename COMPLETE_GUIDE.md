# 🔍 Deepfake Detection Application - Complete Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Installation & Running

#### Step 1: Ensure Backend is Running
```bash
cd C:\Users\siddh\Desktop\deepfake
python run_backend.py
```
Expected output:
```
Model loaded successfully
Uvicorn running on http://127.0.0.1:8000
```

#### Step 2: Start Frontend Server
```bash
cd C:\Users\siddh\Desktop\deepfake\frontend
python -m http.server 8001
```
Expected output:
```
Serving HTTP on :: port 8001 (http://[::]:8001/) ...
```

#### Step 3: Open Application
```
Open browser to: http://localhost:8001
```

## 📖 User Interface Guide

### 🎯 Main Tabs

#### 📊 Analysis Tab (Default)
**Purpose**: Upload and analyze deepfake media

**Features**:
- Select media type (Image or Video)
- Drag & drop upload area
- File validation and size checking
- Real-time progress indicator
- Confidence score visualization
- Detailed analysis breakdown
- Download report button

**Workflow**:
1. Choose media type at top
2. Drag file into upload area
3. Watch progress bar (0-100%)
4. Review verdict (✅ REAL or ❌ FAKE)
5. Check confidence and details
6. Click "📥 Download Report" if needed
7. Click "🔄 New Analysis" to continue

**Result Details**:
- **Verdict**: Overall determination
- **Confidence**: How sure the AI is (0-100%)
- **Real/Fake Scores**: Probability breakdown
- **Face Count**: Faces detected in image
- **Per-Face Predictions**: Individual face analysis

---

#### 📜 History Tab
**Purpose**: View all previous analyses

**Features**:
- Shows last 50 analyses
- Displays timestamp for each
- Shows original filename
- Displays verdict and confidence
- Click to reload previous result
- Clear all history option

**Usage**:
1. Click "History" tab
2. See list of all past analyses
3. Click any item to view full results
4. Results load into Analysis tab
5. Use "Clear All" to delete history

**Info Displayed**:
- 📅 Timestamp
- 📄 Original filename
- 📊 Verdict (REAL/FAKE)
- 📈 Confidence percentage

---

#### 📈 Statistics Tab
**Purpose**: Track deepfake detection trends

**Features**:
- **Total Analyses**: Count of all analyses
- **Deepfakes Detected**: Number marked as fake
- **Detection Rate**: Percentage that were fake
- **Average Confidence**: Mean confidence score

**Updates**:
- Automatically updates after each analysis
- Resets when history is cleared
- Real-time calculations

**Use Cases**:
- Monitor detection trends
- Track success rate
- See confidence patterns
- Understand data quality

---

#### ⚙️ Settings Tab
**Purpose**: Configure application behavior

**Available Settings**:
1. **Auto Scroll to Results**
   - Toggle: On/Off
   - Effect: Auto-scroll after analysis completes
   - Default: ON

2. **Show Detailed Analysis**
   - Toggle: On/Off
   - Effect: Display per-face predictions
   - Default: ON

3. **Store Analysis History**
   - Toggle: On/Off
   - Effect: Save results to browser storage
   - Default: ON

**Actions**:
- Click toggle to change setting
- Click "💾 Save Settings"
- Settings persist on reload
- Load automatically on startup

---

#### ❓ Help Tab
**Purpose**: Learn how to use the application

**Sections**:
1. **How to Use** - Step-by-step guide
2. **Understanding Results** - Result explanation
3. **Supported Formats** - File type info
4. **Tips** - Best practices and recommendations

---

### 🌙 Dark Mode Toggle

**Location**: Top-right corner (moon icon)

**Features**:
- Click to toggle between light/dark
- Full color scheme adjustment
- Eye-friendly dark mode
- Preference saved automatically

**Usage**:
1. Look for 🌙 button in header
2. Click to switch to dark mode
3. Appearance changes instantly
4. In dark mode, icon shows ☀️
5. Click again to return to light mode

---

## 📊 Understanding Results

### Verdict Determination

| Verdict | Meaning | Icon | Color |
|---------|---------|------|-------|
| REAL | Appears authentic | ✅ | Green |
| FAKE | Appears synthetic | ❌ | Red |
| UNKNOWN | Inconclusive | ❓ | Gray |

### Confidence Scores

**What it means**:
- 0-50%: Low confidence (inconclusive)
- 50-70%: Medium confidence (likely accurate)
- 70-90%: High confidence (probably accurate)
- 90-100%: Very high confidence (very likely accurate)

**How to interpret**:
- Higher = AI is more confident in its verdict
- Always consider the absolute score, not just the percentage
- Very different real/fake scores = clearer determination
- Close real/fake scores = uncertain, needs verification

### Real Score vs Fake Score

**Real Score**: Probability the image is authentic
**Fake Score**: Probability the image is synthetic

**How to read**:
- If Real Score > 80% → Likely authentic
- If Fake Score > 80% → Likely synthetic
- If both ~50% → Inconclusive (get second opinion)

### Face Count

**Meaning**:
- Number of faces detected in the media
- Helps identify number of people analyzed
- Useful for understanding manipulation

**Per-Face Data**:
- Each face gets individual Real/Fake score
- Helpful for identifying partial manipulation
- Shows variation across detected faces

---

## 💾 Data Management

### Automatic Storage

**What's Stored**:
- ✅ Analysis history (filename, verdict, timestamp, confidence)
- ✅ User settings (preferences)
- ✅ Theme preference (light/dark)

**Where**: Browser's localStorage
**Size**: ~5-10 MB typical
**Limit**: 50 most recent analyses

**What's NOT Stored**:
- ❌ Uploaded files (deleted after analysis)
- ❌ Personal data
- ❌ API credentials

### Data Privacy

✅ **All Local**
- No data sent to external services
- No cloud storage
- No third-party tracking
- Your data stays on your computer

### Clearing Data

**Clear History**:
1. Go to History tab
2. Click "Clear All" button
3. Confirm deletion
4. History deleted from browser

**Clear Single Item**:
- Currently not supported
- Clear all history and re-upload files

**Clear Settings**:
- Can't directly clear settings
- Modify settings and save to change

---

## 🚀 Advanced Features

### Download Report

**What's Included**:
- Timestamp of analysis
- Verdict and confidence
- Real/Fake probability
- Face count
- Full analysis data
- Per-face predictions

**File Format**: JSON (text format)

**How to Download**:
1. Complete an analysis
2. Click "📥 Download Report" button
3. File automatically downloads
4. Named: `deepfake_report_[timestamp].json`

**Using the Report**:
- Open with text editor
- Import into data analysis tools
- Archive for records
- Share with others
- Use for external processing

### Export JSON Data

**Data Structure**:
```json
{
  "timestamp": "2026-01-20T...",
  "verdict": "FAKE",
  "confidence": 0.875,
  "realScore": 0.125,
  "fakeScore": 0.875,
  "facesDetected": 2,
  "fullAnalysis": {
    "face_count": 2,
    "per_face_predictions": [...]
  }
}
```

---

## 📚 Best Practices

### For Best Results

1. **File Quality**
   - Use clear, well-lit images
   - High resolution recommended
   - Avoid heavily compressed files

2. **Multiple Analyses**
   - Test suspicious media multiple times
   - Try different angles/frames for videos
   - Compare with trusted authentic media

3. **Confidence Verification**
   - Don't rely on single analysis
   - Use secondary tools for verification
   - Consult experts for critical decisions

4. **Data Management**
   - Review statistics regularly
   - Keep useful reports downloaded
   - Clear old history when needed

### When to Verify

✅ **Always verify with experts**:
- For legal proceedings
- For major decisions
- For public announcements
- For news/media organizations

⚠️ **Get professional analysis for**:
- High-value decisions
- Legal requirements
- Critical information
- Public statements

---

## 🐛 Troubleshooting

### Application Won't Load

**Problem**: Blank page or "Cannot connect"

**Solutions**:
1. Check both servers running
2. Backend: `http://localhost:8000/health` should show JSON
3. Frontend: `http://localhost:8001` should load page
4. Check Windows Firewall isn't blocking ports
5. Try different browser
6. Clear browser cache (Ctrl+Shift+Delete)

### File Upload Fails

**Problem**: "File too large" or upload error

**Solutions**:
- File size must be < 100 MB
- Try compressing the file
- Verify file format is supported
- Check backend is running
- Check browser console for errors (F12)

### Results Not Showing

**Problem**: Analysis completes but results don't display

**Solutions**:
- Check "Show Details" setting is ON
- Open browser DevTools (F12)
- Check Console for errors
- Verify API is responding: `http://localhost:8000/health`
- Try refreshing page

### History Not Saving

**Problem**: History disappears after reload

**Solutions**:
- Check "Store History" setting is ON
- Verify localStorage is enabled in browser
- Disable privacy/incognito mode
- Clear browser cache
- Try a different browser

### Dark Mode Not Working

**Problem**: Theme toggle not responding

**Solutions**:
- Refresh page (Ctrl+R or F5)
- Clear browser cache
- Check DevTools for errors (F12)
- Try different browser
- Verify JavaScript is enabled

---

## 🔧 Technical Support

### Using Browser DevTools

**Open DevTools**: Press `F12` or `Ctrl+Shift+I`

**Check Console**:
1. Click "Console" tab
2. Look for error messages
3. Note any red errors
4. Check API responses

**Check Network**:
1. Click "Network" tab
2. Do an analysis
3. Look for POST to `/analyze/image`
4. Check response status (should be 200)

**Check Storage**:
1. Click "Application" or "Storage" tab
2. Expand "Local Storage"
3. Click `http://localhost:8001`
4. View saved data

### Common Error Messages

| Error | Cause | Fix |
|-------|-------|-----|
| "Cannot connect to backend" | Backend not running | Start `python run_backend.py` |
| "File too large" | File > 100 MB | Reduce file size |
| "Unsupported format" | Wrong file type | Use JPG, PNG, MP4, etc. |
| "API Error 500" | Backend crash | Restart backend |
| "Network error" | Connection issue | Check firewall, ports |

---

## 📖 Documentation Files

| File | Purpose |
|------|---------|
| README.md | Project overview |
| QUICK_START.md | Getting started guide |
| ENHANCEMENTS.md | Detailed features |
| ENHANCEMENT_SUMMARY.md | Summary of changes |
| VERIFICATION_REPORT.md | Technical verification |
| This File | Complete user guide |

---

## 🎯 Example Workflows

### Scenario 1: Verify a Suspicious Image

```
1. Open http://localhost:8001
2. Make sure Image is selected
3. Drag the suspicious image into upload area
4. Click "Analyze Now"
5. Wait for progress bar to complete
6. Check the verdict
7. Review confidence score
8. Look at Real/Fake scores
9. If confidence low, try image analysis tools
10. Download report if needed
11. Go to History to see all results
```

### Scenario 2: Track Detection Patterns

```
1. Analyze several media samples
2. Click Statistics tab
3. Note total analyses
4. Note detection rate
5. Note average confidence
6. Analyze more samples
7. Compare statistics
8. Review trends in History tab
9. Understand patterns
```

### Scenario 3: Configure for Team Use

```
1. Click Settings tab
2. Disable "Store History" if shared computer
3. Or enable if individual use
4. Enable "Auto Scroll" for convenience
5. Enable "Show Details" for analysis
6. Click "Save Settings"
7. Settings persist for future use
```

---

## 🚀 Tips & Tricks

### Time-Saving Tips
- ⌨️ Use keyboard: Tab to navigate, Enter to click
- 🖱️ Drag & drop is faster than clicking upload
- 💾 Download reports regularly for archiving
- 🌙 Use dark mode for late-night analysis

### Accuracy Tips
- 📸 Use high-quality source images
- 🔍 Compare multiple analyses
- 📊 Check statistics for patterns
- 🧠 Don't rely 100% on AI results

### Data Management Tips
- 📝 Keep history for trends
- 📥 Download important reports
- 🗑️ Clear old history regularly
- 🔄 Review statistics monthly

---

## 📞 Getting Help

### Quick Reference
- **App won't start**: Check both servers running
- **Upload fails**: Check file size < 100 MB
- **Results wrong**: Try multiple analyses, compare
- **Settings lost**: Check browser storage enabled

### Where to Look
1. **QUICK_START.md** - Getting started
2. **ENHANCEMENTS.md** - All features explained
3. **Browser Console** - Error messages (F12)
4. **Settings Tab** - Configure options

---

## ✅ Requirements Checklist

Before using the app:
- ✅ Python 3.11+ installed
- ✅ All Python packages installed
- ✅ Backend server running (port 8000)
- ✅ Frontend server running (port 8001)
- ✅ Modern web browser
- ✅ Port 8000 and 8001 not blocked

---

## 🎓 Learning More

### About Deepfakes
- Research credible sources
- Understand AI limitations
- Learn about detection methods
- Follow security updates

### About This App
- Read ENHANCEMENTS.md for full features
- Check VERIFICATION_REPORT.md for technical details
- Review ENHANCEMENT_SUMMARY.md for overview
- Explore source code for learning

---

## 🎉 You're All Set!

Your deepfake detection application is ready to use. Here's your quick checklist:

- ✅ Backend running on port 8000
- ✅ Frontend running on port 8001
- ✅ Application accessible at http://localhost:8001
- ✅ All features working
- ✅ Documentation available
- ✅ Ready to analyze media

**Start by uploading an image and checking the results!** 🚀

---

**Need Help?**
1. Check QUICK_START.md for basic info
2. Check ENHANCEMENTS.md for feature details
3. Open browser DevTools (F12) to debug
4. Verify both servers are running
5. Clear browser cache and try again

**Happy deepfake detecting!** 🔍✨

---

*Last Updated: January 20, 2026*  
*Version: Enhanced Frontend v2.0*  
*Status: Production Ready* ✅
