// Documents Page JavaScript
const API_BASE_URL = 'https://illustration-bracelet-voltage-laden.trycloudflare.com';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeTheme();
    setupThemeToggle();
    loadDocuments();
});

// Theme Management
function initializeTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function setupThemeToggle() {
    const themeToggle = document.getElementById('themeToggle');
    themeToggle.addEventListener('click', toggleTheme);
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

// Load Documents
async function loadDocuments() {
    const container = document.getElementById('documentsList');

    try {
        // Read .file_counter to get total number of files
        const response = await fetch('../data/.file_counter');
        if (!response.ok) {
            throw new Error('No documents found');
        }

        const counterText = await response.text();
        const totalFiles = parseInt(counterText.trim());

        if (totalFiles === 0 || isNaN(totalFiles)) {
            container.innerHTML = `
                <div style="text-align: center; padding: 3rem; color: var(--text-muted);">
                    <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="margin: 0 auto 1rem; color: var(--border);">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                        <polyline points="14 2 14 8 20 8"></polyline>
                    </svg>
                    <p style="font-size: 1.125rem;">No documents yet</p>
                    <p style="margin-top: 0.5rem;">Upload your first invoice to get started!</p>
                    <a href="/" class="btn btn-primary" style="margin-top: 1rem; display: inline-flex;">Upload Invoice</a>
                </div>
            `;
            return;
        }

        // Create document cards for all files
        const documents = [];
        for (let i = totalFiles; i >= 1; i--) {
            documents.push(createDocumentCard(i));
        }

        container.innerHTML = documents.join('');

    } catch (error) {
        console.error('Error loading documents:', error);
        container.innerHTML = `
            <div style="text-align: center; padding: 3rem; color: var(--error);">
                <p>Error loading documents</p>
                <p style="margin-top: 0.5rem; font-size: 0.875rem;">${error.message}</p>
            </div>
        `;
    }
}

function createDocumentCard(fileId) {
    return `
        <div class="document-card">
            <div class="document-icon">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                    <polyline points="14 2 14 8 20 8"></polyline>
                    <line x1="16" y1="13" x2="8" y2="13"></line>
                    <line x1="16" y1="17" x2="8" y2="17"></line>
                </svg>
            </div>
            <div class="document-info">
                <h3>Invoice #${fileId}</h3>
                <p>File ID: ${fileId}</p>
            </div>
            <div class="document-actions">
                <a href="/edit?id=${fileId}" class="btn btn-primary">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                    </svg>
                    Edit
                </a>
            </div>
        </div>
    `;
}
