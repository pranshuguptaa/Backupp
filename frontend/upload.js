// Upload Page JavaScript
const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');
const statusSection = document.getElementById('statusSection');
const processingIndicator = document.getElementById('processingIndicator');

// State
let selectedFile = null;
let cameraStream = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeTheme();
    setupEventListeners();
});

// Theme Management
function initializeTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
}

function updateThemeIcon(theme) {
    const sunIcon = document.getElementById('sunIcon');
    const moonIcon = document.getElementById('moonIcon');
    if (theme === 'light') {
        sunIcon.style.display = 'none';
        moonIcon.style.display = 'block';
    } else {
        sunIcon.style.display = 'block';
        moonIcon.style.display = 'none';
    }
}

function setupEventListeners() {
    //Theme toggle
    const themeToggle = document.getElementById('themeToggle');
    themeToggle.addEventListener('click', toggleTheme);

    // Upload area click
    uploadArea.addEventListener('click', () => fileInput.click());

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // Upload button
    uploadBtn.addEventListener('click', processFile);

    // Camera button
    const cameraBtn = document.getElementById('cameraBtn');
    cameraBtn.addEventListener('click', openCamera);

    // Load existing file
    loadBtn.addEventListener('click', loadExistingFile);
    loadFileId.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') loadExistingFile();
    });
}

// Camera Functions
async function openCamera() {
    const modal = document.getElementById('cameraModal');
    const video = document.getElementById('cameraVideo');
    const captureBtn = document.getElementById('captureBtn');
    const closeBtn = document.getElementById('closeCameraBtn');

    modal.style.display = 'flex';

    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment' } // Use back camera on mobile
        });
        video.srcObject = cameraStream;

        // Setup camera controls
        captureBtn.onclick = capturePhoto;
        closeBtn.onclick = closeCamera;

    } catch (error) {
        console.error('Camera error:', error);
        alert('Unable to access camera. Please check permissions or use file upload instead.');
        closeCamera();
    }
}

function capturePhoto() {
    const video = document.getElementById('cameraVideo');
    const canvas = document.getElementById('cameraCanvas');
    const captureBtn = document.getElementById('captureBtn');
    const retakeBtn = document.getElementById('retakeBtn');
    const useBtn = document.getElementById('useCaptureBtn');

    // Set canvas size to match video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    // Draw video frame to canvas
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);

    // Show captured image
    video.style.display = 'none';
    canvas.style.display = 'block';

    // Switch buttons
    captureBtn.style.display = 'none';
    retakeBtn.style.display = 'block';
    useBtn.style.display = 'block';

    // Setup button handlers
    retakeBtn.onclick = retakePhoto;
    useBtn.onclick = useCapturedPhoto;
}

function retakePhoto() {
    const video = document.getElementById('cameraVideo');
    const canvas = document.getElementById('cameraCanvas');
    const captureBtn = document.getElementById('captureBtn');
    const retakeBtn = document.getElementById('retakeBtn');
    const useBtn = document.getElementById('useCaptureBtn');

    // Show video again
    video.style.display = 'block';
    canvas.style.display = 'none';

    // Switch buttons back
    captureBtn.style.display = 'block';
    retakeBtn.style.display = 'none';
    useBtn.style.display = 'none';
}

function useCapturedPhoto() {
    const canvas = document.getElementById('cameraCanvas');

    // Convert canvas to blob
    canvas.toBlob((blob) => {
        // Create a File object from blob
        const file = new File([blob], 'camera-capture.jpg', { type: 'image/jpeg' });

        // Set as selected file
        selectedFile = file;
        updateUploadArea();
        uploadBtn.disabled = false;

        // Close camera
        closeCamera();

        showSuccess('Photo captured! Click "Process Invoice" to continue.');
    }, 'image/jpeg', 0.9);
}

function closeCamera() {
    const modal = document.getElementById('cameraModal');
    const video = document.getElementById('cameraVideo');
    const canvas = document.getElementById('cameraCanvas');
    const captureBtn = document.getElementById('captureBtn');
    const retakeBtn = document.getElementById('retakeBtn');
    const useBtn = document.getElementById('useCaptureBtn');

    // Stop camera stream
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    // Reset UI
    video.style.display = 'block';
    canvas.style.display = 'none';
    captureBtn.style.display = 'block';
    retakeBtn.style.display = 'none';
    useBtn.style.display = 'none';
    modal.style.display = 'none';
}

// File Selection
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        selectedFile = file;
        updateUploadArea();
        uploadBtn.disabled = false;
    }
}

function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');

    const file = e.dataTransfer.files[0];
    if (file) {
        selectedFile = file;
        fileInput.files = e.dataTransfer.files;
        updateUploadArea();
        uploadBtn.disabled = false;
    }
}

function updateUploadArea() {
    const uploadText = uploadArea.querySelector('.upload-text');
    uploadText.textContent = `Selected: ${selectedFile.name}`;
    uploadText.style.color = '#6366f1';
}

// Process File
async function processFile() {
    if (!selectedFile) return;

    // Show uploading state on button
    const originalButtonContent = uploadBtn.innerHTML;
    uploadBtn.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="animation: spin 1s linear infinite;">
            <circle cx="12" cy="12" r="10"></circle>
        </svg>
        Uploading...
    `;
    uploadBtn.disabled = true;

    statusSection.style.display = 'block';
    processingIndicator.style.display = 'block';

    resetStatus();

    try {
        updateStatus(1, 'active', 'Uploading file...');

        const formData = new FormData();
        formData.append('file', selectedFile);

        const response = await fetch(`${API_BASE_URL}/api/upload-process`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }

        const result = await response.json();
        const fileId = result.file_id;
        const confidenceScore = result.confidence_score || 0;

        // Update button to show processing
        uploadBtn.innerHTML = `
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="animation: spin 1s linear infinite;">
                <circle cx="12" cy="12" r="10"></circle>
            </svg>
            Processing...
        `;

        // Update status steps
        updateStatus(1, 'completed', 'File uploaded successfully');
        await sleep(500);
        updateStatus(2, 'completed', 'Text extracted via OCR');
        await sleep(500);
        updateStatus(3, 'completed', 'JSON mapping complete');
        await sleep(500);
        updateStatus(4, 'completed', `Score calculated: ${confidenceScore}%`);

        processingIndicator.style.display = 'none';

        // Check confidence score
        if (confidenceScore < 50) {
            // Show low confidence warning
            await sleep(1000);
            showError(`Low confidence score (${confidenceScore}%). Please reupload a clearer image.`);

            // Redirect to upload page after 3 seconds
            setTimeout(() => {
                window.location.href = '/';
            }, 3000);
        } else {
            // Show success and redirect to edit page
            await sleep(1000);
            showSuccess('Processing complete! Redirecting to edit page...');

            setTimeout(() => {
                window.location.href = `/edit?id=${fileId}`;
            }, 1500);
        }

    } catch (error) {
        console.error('Processing error:', error);
        processingIndicator.style.display = 'none';

        // Restore button
        uploadBtn.innerHTML = originalButtonContent;
        uploadBtn.disabled = false;

        alert(`Error: ${error.message}`);
    }
}

// Load Existing File
function loadExistingFile() {
    const fileId = loadFileId.value;

    if (!fileId || fileId < 1) {
        alert('Please enter a valid file ID');
        return;
    }

    window.location.href = `/edit?id=${fileId}`;
}

// Helper Functions
function resetStatus() {
    for (let i = 1; i <= 4; i++) {
        const step = document.getElementById(`step${i}`);
        const status = document.getElementById(`step${i}Status`);
        step.classList.remove('active', 'completed');
        status.textContent = 'Pending...';
    }
}

function updateStatus(stepNum, state, message) {
    const step = document.getElementById(`step${stepNum}`);
    const status = document.getElementById(`step${stepNum}Status`);

    step.classList.remove('active', 'completed');
    if (state !== 'pending') {
        step.classList.add(state);
    }
    status.textContent = message;
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

function showSuccess(message) {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: linear-gradient(135deg, #10b981, #059669);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

function showError(message) {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: linear-gradient(135deg, #ef4444, #dc2626);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);
