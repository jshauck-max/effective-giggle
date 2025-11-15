// DOM elements
const uploadSection = document.getElementById('uploadSection');
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const previewSection = document.getElementById('previewSection');
const imagePreview = document.getElementById('imagePreview');
const analyzeBtn = document.getElementById('analyzeBtn');
const cancelBtn = document.getElementById('cancelBtn');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const analysisContent = document.getElementById('analysisContent');
const newAnalysisBtn = document.getElementById('newAnalysisBtn');
const errorSection = document.getElementById('errorSection');
const errorMessage = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');

let selectedFile = null;

// File input change handler
imageInput.addEventListener('change', handleFileSelect);

// Drag and drop handlers
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
});

// Button handlers
analyzeBtn.addEventListener('click', analyzeFace);
cancelBtn.addEventListener('click', resetUpload);
newAnalysisBtn.addEventListener('click', resetUpload);
retryBtn.addEventListener('click', resetUpload);

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

function handleFile(file) {
    // Validate file type
    if (!file.type.startsWith('image/')) {
        showError('Please select a valid image file');
        return;
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        showError('Image file is too large. Please choose an image under 10MB');
        return;
    }

    selectedFile = file;

    // Preview the image
    const reader = new FileReader();
    reader.onload = (e) => {
        imagePreview.src = e.target.result;
        uploadArea.style.display = 'none';
        previewSection.style.display = 'block';
    };
    reader.readAsDataURL(file);
}

async function analyzeFace() {
    if (!selectedFile) {
        showError('Please select an image first');
        return;
    }

    // Show loading state
    previewSection.style.display = 'none';
    loadingSection.style.display = 'block';
    errorSection.style.display = 'none';

    const formData = new FormData();
    formData.append('image', selectedFile);

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Analysis failed');
        }

        // Show results
        displayResults(data);

    } catch (error) {
        showError(error.message || 'Failed to analyze image. Please try again.');
        loadingSection.style.display = 'none';
    }
}

function displayResults(data) {
    loadingSection.style.display = 'none';
    resultsSection.style.display = 'block';
    analysisContent.textContent = data.analysis;
}

function showError(message) {
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
    uploadSection.style.display = 'none';
    loadingSection.style.display = 'none';
    resultsSection.style.display = 'none';
}

function resetUpload() {
    selectedFile = null;
    imageInput.value = '';
    uploadArea.style.display = 'block';
    previewSection.style.display = 'none';
    loadingSection.style.display = 'none';
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';
    uploadSection.style.display = 'block';
}
