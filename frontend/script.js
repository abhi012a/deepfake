/**
 * Deepfake Detection Frontend - Enhanced
 * Tab-based UI with history, statistics, settings, and help
 */

const API_BASE_URL = 'http://localhost:8000';
const STORAGE_KEY_HISTORY = 'deepfake_analysis_history';
const STORAGE_KEY_SETTINGS = 'deepfake_settings';

let selectedFile = null;
let analysisResult = null;

// Default Settings
const defaultSettings = {
    autoScroll: true,
    showDetails: true,
    storeHistory: true
};

let settings = { ...defaultSettings };

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadSettings();
    setupEventListeners();
    setupTabNavigation();
    loadHistory();
    updateStatistics();
    checkAPIHealth();
    
    // Set up refresh status button
    const refreshBtn = document.getElementById('refreshStatusBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', checkAPIHealth);
    }
});

/**
 * Setup tab navigation
 */
function setupTabNavigation() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabName = btn.getAttribute('data-tab');

            // Remove active class from all buttons and contents
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));

            // Add active class to clicked button and corresponding content
            btn.classList.add('active');
            document.getElementById(`${tabName}-tab`).classList.add('active');

            if (tabName === 'statistics') {
                updateStatistics();
            }
        });
    });
}

/**
 * Setup all event listeners
 */
function setupEventListeners() {
    // Drop Zone
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');

    dropZone.addEventListener('click', () => fileInput.click());
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });
    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('drag-over');
    });
    dropZone.addEventListener('drop', handleFileDrop);

    // File input
    fileInput.addEventListener('change', handleFileSelect);

    // Analyze Button
    document.getElementById('analyzeBtn').addEventListener('click', analyzeMedia);
    document.getElementById('clearBtn')?.addEventListener('click', clearSelection);

    // Media Type Selector
    document.querySelectorAll('input[name="media_type"]').forEach(radio => {
        radio.addEventListener('change', updateFileInputAccept);
    });

    // Result Buttons
    document.getElementById('newAnalysisBtn')?.addEventListener('click', resetForm);
    document.getElementById('downloadReportBtn')?.addEventListener('click', downloadReport);
    document.getElementById('retryBtn')?.addEventListener('click', resetForm);

    // Theme Toggle
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);

    // History
    document.getElementById('clearHistoryBtn')?.addEventListener('click', clearHistory);

    // Settings
    document.getElementById('saveSettingsBtn')?.addEventListener('click', saveSettings);

    // Load existing settings into UI
    document.getElementById('autoScroll').checked = settings.autoScroll;
    document.getElementById('showDetails').checked = settings.showDetails;
    document.getElementById('storeHistory').checked = settings.storeHistory;
}

/**
 * Handle file selection
 */
function handleFileSelect(event) {
    const files = event.target.files;
    if (files.length > 0) {
        selectFile(files[0]);
    }
}

/**
 * Handle file drop
 */
function handleFileDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    const dropZone = document.getElementById('dropZone');
    dropZone.classList.remove('drag-over');

    const files = event.dataTransfer.files;
    if (files.length > 0) {
        selectFile(files[0]);
    }
}

/**
 * Select a file
 */
function selectFile(file) {
    selectedFile = file;

    // Validate file size (max 100MB)
    const maxSize = 100 * 1024 * 1024;
    if (file.size > maxSize) {
        showError(`File too large! Maximum size is 100MB. Your file is ${(file.size / (1024 * 1024)).toFixed(2)}MB`);
        return;
    }

    // Update file info display
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const fileSize = document.getElementById('fileSize');

    fileName.textContent = `📄 File: ${file.name}`;
    fileSize.textContent = `Size: ${(file.size / (1024 * 1024)).toFixed(2)} MB`;
    fileInfo.classList.remove('hidden');
    document.getElementById('clearBtn').classList.remove('hidden');
    document.getElementById('analyzeBtn').disabled = false;

    // Hide results and errors
    hideResults();
}

/**
 * Clear file selection
 */
function clearSelection() {
    selectedFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('fileInfo').classList.add('hidden');
    document.getElementById('clearBtn').classList.add('hidden');
    document.getElementById('analyzeBtn').disabled = true;
}

/**
 * Update file input accept attribute
 */
function updateFileInputAccept() {
    const mediaType = document.querySelector('input[name="media_type"]:checked').value;
    document.getElementById('fileInput').accept = mediaType === 'image' ? 'image/*' : 'video/*';
}

/**
 * Analyze media
 */
async function analyzeMedia() {
    if (!selectedFile) {
        showError('Please select a file first');
        return;
    }

    hideResults();
    showProgress();

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        // Update progress
        updateProgress(10, 'Uploading file...');

        const response = await fetch(`${API_BASE_URL}/analyze/image`, {
            method: 'POST',
            body: formData
        });

        updateProgress(50, 'Processing with AI model...');

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `API Error: ${response.status}`);
        }

        const result = await response.json();
        updateProgress(100, 'Analysis complete!');

        // Wait a moment for progress animation to complete
        setTimeout(() => {
            analysisResult = result;
            displayResults(result);
            if (settings.storeHistory) {
                addToHistory(result);
            }
            updateStatistics();
        }, 500);

    } catch (error) {
        hideProgress();
        showError(`Analysis failed: ${error.message}`);
    }
}

/**
 * Show progress section
 */
function showProgress() {
    document.getElementById('progressSection').classList.remove('hidden');
    document.getElementById('resultsSection').classList.add('hidden');
    document.getElementById('errorSection').classList.add('hidden');
}

/**
 * Update progress
 */
function updateProgress(percent, label) {
    const fill = document.getElementById('progressFill');
    const percentSpan = document.getElementById('progressPercent');
    const labelSpan = document.getElementById('progressLabel');

    fill.style.width = percent + '%';
    percentSpan.textContent = percent + '%';
    labelSpan.textContent = label;
}

/**
 * Hide progress section
 */
function hideProgress() {
    document.getElementById('progressSection').classList.add('hidden');
}

/**
 * Display results
 */
function displayResults(result) {
    hideProgress();
    document.getElementById('resultsSection').classList.remove('hidden');

    // Verdict Card
    const verdict = result.analysis?.overall_prediction || 'UNKNOWN';
    const confidence = (result.confidence || 0) * 100;
    const realScore = ((result.real_probability || 0) * 100);
    const fakeScore = ((result.fake_probability || 0) * 100);

    const verdictContent = document.getElementById('verdictContent');
    verdictContent.innerHTML = `
        <div class="verdict-badge">${verdict === 'REAL' ? '✅' : '❌'}</div>
        <div class="verdict-label ${verdict.toLowerCase()}">${verdict}</div>
        <div class="verdict-confidence">${confidence.toFixed(1)}% Confidence</div>
        ${result.analysis?.face_count ? `<p style="margin-top: 10px; color: #666;">Faces Detected: <strong>${result.analysis.face_count}</strong></p>` : ''}
    `;

    // Confidence Scores
    document.getElementById('realScore').textContent = realScore.toFixed(1) + '%';
    document.getElementById('fakeScore').textContent = fakeScore.toFixed(1) + '%';
    document.getElementById('realBar').style.width = realScore + '%';
    document.getElementById('fakeBar').style.width = fakeScore + '%';

    // Detailed Analysis
    if (settings.showDetails) {
        displayDetailedAnalysis(result);
    }

    // Recommendation
    const recommendation = generateRecommendation(verdict, confidence);
    document.getElementById('recommendationText').textContent = recommendation;

    if (settings.autoScroll) {
        setTimeout(() => {
            document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });
        }, 100);
    }
}

/**
 * Display detailed analysis
 */
function displayDetailedAnalysis(result) {
    const analysis = result.analysis || {};
    let html = '<h3>📊 Detailed Analysis</h3>';

    // Overall metrics
    html += '<div class="analysis-grid">';
    html += `<div class="analysis-item">
                <div class="analysis-label">Faces Detected</div>
                <div class="analysis-value">${analysis.face_count || 0}</div>
            </div>`;

    if (analysis.per_face_predictions && analysis.per_face_predictions.length > 0) {
        html += `<div class="analysis-item">
                    <div class="analysis-label">Total Predictions</div>
                    <div class="analysis-value">${analysis.per_face_predictions.length}</div>
                </div>`;
    }

    html += `<div class="analysis-item">
                <div class="analysis-label">Overall Verdict</div>
                <div class="analysis-value">${analysis.overall_prediction || 'N/A'}</div>
            </div>`;
    html += '</div>';

    // Per-face predictions
    if (analysis.per_face_predictions && analysis.per_face_predictions.length > 0) {
        html += '<div class="per-face-list">';
        html += '<h4 style="margin-bottom: 10px;">Per-Face Predictions:</h4>';
        analysis.per_face_predictions.forEach((pred, idx) => {
            const realPct = ((pred.real_score || 0) * 100).toFixed(1);
            const fakePct = ((pred.fake_score || 0) * 100).toFixed(1);
            html += `<div class="face-item">
                        <div class="face-title">Face ${idx + 1}</div>
                        <div class="face-prediction">• Real: <strong>${realPct}%</strong></div>
                        <div class="face-prediction">• Fake: <strong>${fakePct}%</strong></div>
                        <div class="face-prediction">• Prediction: <strong>${pred.prediction || 'N/A'}</strong></div>
                    </div>`;
        });
        html += '</div>';
    }

    // Analysis notes
    if (analysis.analysis_notes) {
        html += `<div style="margin-top: 15px; padding: 15px; background: var(--border-color); border-radius: 8px;">
                    <strong>Analysis Notes:</strong>
                    <p style="margin-top: 5px; color: #666;">${analysis.analysis_notes}</p>
                </div>`;
    }

    document.getElementById('detailedAnalysis').innerHTML = html;
}

/**
 * Generate recommendation text
 */
function generateRecommendation(verdict, confidence) {
    if (verdict === 'FAKE') {
        return `⚠️ This media appears to be ${confidence > 90 ? 'highly ' : ''}likely synthetic or manipulated. We recommend extreme caution before sharing or acting on the information in this media. Always verify with trusted sources and consider having professionals analyze it further.`;
    } else if (verdict === 'REAL') {
        return `✅ This media appears to be authentic based on our analysis (${confidence.toFixed(1)}% confidence). However, no detection system is 100% accurate. For critical decisions, consider additional verification methods.`;
    } else {
        return `❓ The analysis is inconclusive. Consider consulting additional verification tools or experts for a definitive assessment.`;
    }
}

/**
 * Add to history
 */
function addToHistory(result) {
    const history = getHistory();
    const timestamp = new Date().toLocaleString();
    const verdict = result.analysis?.overall_prediction || 'UNKNOWN';
    const confidence = (result.confidence || 0) * 100;

    history.unshift({
        id: Date.now(),
        timestamp,
        filename: selectedFile.name,
        verdict,
        confidence: confidence.toFixed(1),
        result: result
    });

    // Keep only last 50 analyses
    if (history.length > 50) {
        history.pop();
    }

    localStorage.setItem(STORAGE_KEY_HISTORY, JSON.stringify(history));
    loadHistory();
}

/**
 * Get history from localStorage
 */
function getHistory() {
    const stored = localStorage.getItem(STORAGE_KEY_HISTORY);
    return stored ? JSON.parse(stored) : [];
}

/**
 * Load and display history
 */
function loadHistory() {
    const history = getHistory();
    const historyList = document.getElementById('historyList');

    if (history.length === 0) {
        historyList.innerHTML = '<div class="empty-state"><p>No analysis history yet. Start by analyzing some media!</p></div>';
        return;
    }

    let html = '';
    history.forEach(item => {
        const verdictColor = item.verdict === 'REAL' ? 'real' : 'fake';
        html += `<div class="history-item" onclick="loadHistoryItem(${item.id})">
                    <div class="history-time">📅 ${item.timestamp}</div>
                    <div class="history-file" style="color: #666; font-size: 0.9rem;">📄 ${item.filename}</div>
                    <div class="history-verdict ${verdictColor}">${item.verdict}</div>
                    <div class="history-confidence">Confidence: ${item.confidence}%</div>
                </div>`;
    });

    historyList.innerHTML = html;
}

/**
 * Load history item and display it
 */
function loadHistoryItem(id) {
    const history = getHistory();
    const item = history.find(h => h.id === id);
    if (item) {
        analysisResult = item.result;
        displayResults(item.result);
        document.querySelector('[data-tab="analysis"]').click();
    }
}

/**
 * Clear history
 */
function clearHistory() {
    if (confirm('Are you sure you want to clear all analysis history? This cannot be undone.')) {
        localStorage.removeItem(STORAGE_KEY_HISTORY);
        loadHistory();
        updateStatistics();
    }
}

/**
 * Update statistics
 */
function updateStatistics() {
    const history = getHistory();

    const totalAnalyses = history.length;
    const detectedFakes = history.filter(h => h.verdict === 'FAKE').length;
    const detectionRate = totalAnalyses > 0 ? ((detectedFakes / totalAnalyses) * 100).toFixed(1) : 0;
    const avgConfidence = totalAnalyses > 0 ? (history.reduce((sum, h) => sum + parseFloat(h.confidence), 0) / totalAnalyses).toFixed(1) : 0;

    document.getElementById('totalAnalyses').textContent = totalAnalyses;
    document.getElementById('detectedFakes').textContent = detectedFakes;
    document.getElementById('detectionRate').textContent = detectionRate + '%';
    document.getElementById('avgConfidence').textContent = avgConfidence + '%';
}

/**
 * Save settings
 */
function saveSettings() {
    settings.autoScroll = document.getElementById('autoScroll').checked;
    settings.showDetails = document.getElementById('showDetails').checked;
    settings.storeHistory = document.getElementById('storeHistory').checked;

    localStorage.setItem(STORAGE_KEY_SETTINGS, JSON.stringify(settings));
    alert('Settings saved successfully!');
}

/**
 * Load settings from localStorage
 */
function loadSettings() {
    const stored = localStorage.getItem(STORAGE_KEY_SETTINGS);
    if (stored) {
        settings = { ...defaultSettings, ...JSON.parse(stored) };
    }
}

/**
 * Toggle dark mode
 */
function toggleTheme() {
    document.body.classList.toggle('dark-mode');
    const isDarkMode = document.body.classList.contains('dark-mode');
    localStorage.setItem('darkMode', isDarkMode ? 'true' : 'false');
    updateThemeToggleIcon();
}

/**
 * Update theme toggle icon
 */
function updateThemeToggleIcon() {
    const btn = document.getElementById('themeToggle');
    const isDarkMode = document.body.classList.contains('dark-mode');
    btn.textContent = isDarkMode ? '☀️' : '🌙';
}

/**
 * Initialize theme from localStorage
 */
function initializeTheme() {
    const darkMode = localStorage.getItem('darkMode') === 'true';
    if (darkMode) {
        document.body.classList.add('dark-mode');
        updateThemeToggleIcon();
    }
}

/**
 * Download report
 */
function downloadReport() {
    if (!analysisResult) {
        alert('No analysis result to download');
        return;
    }

    const report = {
        timestamp: new Date().toISOString(),
        verdict: analysisResult.analysis?.overall_prediction,
        confidence: analysisResult.confidence,
        realScore: analysisResult.real_probability,
        fakeScore: analysisResult.fake_probability,
        facesDetected: analysisResult.analysis?.face_count,
        fullAnalysis: analysisResult
    };

    const element = document.createElement('a');
    element.setAttribute('href', 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(report, null, 2)));
    element.setAttribute('download', `deepfake_report_${Date.now()}.json`);
    element.style.display = 'none';

    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
}

/**
 * Show error message
 */
function showError(message) {
    document.getElementById('errorSection').classList.remove('hidden');
    document.getElementById('resultsSection').classList.add('hidden');
    document.getElementById('progressSection').classList.add('hidden');
    document.getElementById('errorMessage').textContent = message;
}

/**
 * Hide results
 */
function hideResults() {
    document.getElementById('resultsSection').classList.add('hidden');
    document.getElementById('errorSection').classList.add('hidden');
    document.getElementById('progressSection').classList.add('hidden');
}

/**
 * Reset form
 */
function resetForm() {
    clearSelection();
    hideResults();
    document.getElementById('fileInput').value = '';
    analysisResult = null;
}

/**
 * Check API health and display status
 */
async function checkAPIHealth() {
    const statusContent = document.getElementById('apiStatusContent');
    
    try {
        // Get API root endpoint status (use /api instead of / to get JSON)
        const rootResponse = await fetch(`${API_BASE_URL}/api`);
        if (!rootResponse.ok) {
            throw new Error(`HTTP ${rootResponse.status}`);
        }
        const rootData = await rootResponse.json();
        
        // Get health endpoint status
        let healthData = null;
        try {
            const healthResponse = await fetch(`${API_BASE_URL}/health`);
            if (healthResponse.ok) {
                healthData = await healthResponse.json();
            }
        } catch (e) {
            // Health endpoint might not be available
        }
        
        // Display status
        displayAPIStatus(rootData, healthData);
        
    } catch (error) {
        statusContent.innerHTML = `
            <div class="status-error">
                <div class="status-indicator offline">●</div>
                <div class="status-info">
                    <div class="status-title">API Offline</div>
                    <div class="status-message">Cannot connect to backend API at ${API_BASE_URL}</div>
                    <div class="status-detail">Make sure the server is running on localhost:8000</div>
                    <div class="status-detail" style="margin-top: 5px; font-size: 0.85rem; color: #999;">Error: ${error.message}</div>
                </div>
            </div>
        `;
        console.error('API health check failed:', error);
    }
}

/**
 * Display API status information
 */
function displayAPIStatus(rootData, healthData) {
    const statusContent = document.getElementById('apiStatusContent');
    
    const isOnline = rootData && rootData.status === 'online';
    const modelLoaded = healthData?.model_loaded || false;
    const faceDetectorLoaded = healthData?.face_detector_loaded || false;
    
    let html = `
        <div class="status-success">
            <div class="status-indicator online">●</div>
            <div class="status-info">
                <div class="status-title">${rootData?.app || 'Deepfake Detection API'}</div>
                <div class="status-message">Status: <strong>${rootData?.status || 'unknown'}</strong></div>
                <div class="status-detail">Version: ${rootData?.version || 'N/A'}</div>
                <div class="status-detail">${rootData?.message || ''}</div>
            </div>
        </div>
    `;
    
    if (healthData) {
        html += `
            <div class="status-details">
                <div class="status-detail-item">
                    <span class="detail-label">Model Status:</span>
                    <span class="detail-value ${modelLoaded ? 'success' : 'warning'}">
                        ${modelLoaded ? '✅ Loaded' : '⚠️ Not Loaded'}
                    </span>
                </div>
                <div class="status-detail-item">
                    <span class="detail-label">Face Detector:</span>
                    <span class="detail-value ${faceDetectorLoaded ? 'success' : 'info'}">
                        ${faceDetectorLoaded ? '✅ Loaded' : 'ℹ️ Optional'}
                    </span>
                </div>
            </div>
        `;
    }
    
    statusContent.innerHTML = html;
}


// Initialize theme on page load
initializeTheme();
