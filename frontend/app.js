// API Configuration
const API_BASE_URL = 'https://illustration-bracelet-voltage-laden.trycloudflare.com';

// State
let selectedFile = null;
let currentFileId = null;
let originalJson = null;

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');
const statusSection = document.getElementById('statusSection');
const resultsSection = document.getElementById('resultsSection');
const processingIndicator = document.getElementById('processingIndicator');
const formContainer = document.getElementById('formContainer');
const saveBtn = document.getElementById('saveBtn');
const currentFileIdSpan = document.getElementById('currentFileId');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
});

function setupEventListeners() {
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

    // Load existing file button
    const loadBtn = document.getElementById('loadBtn');
    const loadFileId = document.getElementById('loadFileId');
    loadBtn.addEventListener('click', loadExistingFile);
    loadFileId.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') loadExistingFile();
    });

    // Save button
    saveBtn.addEventListener('click', saveChanges);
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

// Process File (API 1: Upload & Process)
async function processFile() {
    if (!selectedFile) return;

    // Show status section
    statusSection.style.display = 'block';
    resultsSection.style.display = 'none';
    processingIndicator.style.display = 'block';
    uploadBtn.disabled = true;

    // Reset status
    resetStatus();

    try {
        // Update Step 1
        updateStatus(1, 'active', 'Uploading file...');

        // Create FormData
        const formData = new FormData();
        formData.append('file', selectedFile);

        // Call API 1: Upload and Process
        const response = await fetch(`${API_BASE_URL}/api/upload-process`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }

        const result = await response.json();
        const fileId = result.filename || result.invoice_number || result.file_id;
        currentFileId = fileId;

        // Update all steps as completed
        updateStatus(1, 'completed', 'File uploaded successfully');
        await sleep(500);
        updateStatus(2, 'completed', 'Text extracted via OCR');
        await sleep(500);
        updateStatus(3, 'completed', 'JSON mapping complete');
        await sleep(500);
        updateStatus(4, 'completed', 'Score calculated and stored');

        processingIndicator.style.display = 'none';

        // Wait then fetch results
        await sleep(1000);
        await fetchResults();

    } catch (error) {
        console.error('Processing error:', error);
        processingIndicator.style.display = 'none';
        alert(`Error: ${error.message}`);
        uploadBtn.disabled = false;
    }
}

// Load Existing File
async function loadExistingFile() {
    const fileId = document.getElementById('loadFileId').value;

    if (!fileId || fileId < 1) {
        alert('Please enter a valid file ID');
        return;
    }

    currentFileId = parseInt(fileId);
    statusSection.style.display = 'none';
    resultsSection.style.display = 'none';

    await fetchResults();
}

// Fetch Results (API 2: Get JSON)
async function fetchResults() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/get-json/${currentFileId}`);

        if (!response.ok) {
            throw new Error(`Failed to fetch JSON: ${response.statusText}`);
        }

        const jsonData = await response.json();
        originalJson = jsonData;

        // Display as form
        displayForm(jsonData);

    } catch (error) {
        console.error('Fetch error:', error);
        alert(`Error fetching results: ${error.message}`);
    }
}

// Display Form
function displayForm(data) {
    statusSection.style.display = 'none';
    resultsSection.style.display = 'block';
    currentFileIdSpan.textContent = currentFileId;

    formContainer.innerHTML = generateForm(data);

    // Reset file selection
    selectedFile = null;
    fileInput.value = '';
    uploadBtn.disabled = true;
    const uploadText = uploadArea.querySelector('.upload-text');
    uploadText.textContent = 'Drag & drop invoice here';
    uploadText.style.color = '';
}

// Generate Form HTML
function generateForm(data) {
    let html = '';

    // Company Details Section
    if (data.company_details) {
        html += createFormSection('Company Details', data.company_details, 'company_details');
    }

    // Invoice Info Section
    if (data.invoice_info) {
        html += createFormSection('Invoice Information', data.invoice_info, 'invoice_info');
    }

    // Vendor Details Section
    if (data.vendor_details) {
        html += createFormSection('Vendor Details', data.vendor_details, 'vendor_details');
    }

    // Buyer Details Section
    if (data.buyer_details) {
        html += createFormSection('Buyer Details', data.buyer_details, 'buyer_details');
    }

    // Line Items Section (special handling)
    if (data.line_items && Array.isArray(data.line_items)) {
        html += createLineItemsSection(data.line_items);
    }

    // Financials Section
    if (data.financials) {
        html += createFinancialsSection(data.financials);
    }

    return html;
}

// Create Form Section
function createFormSection(title, data, sectionKey) {
    const fields = Object.entries(data).map(([key, value]) => {
        const label = key.replace(/_/g, ' ');
        return `
            <div class="form-field">
                <label class="form-label">${label}</label>
                <input type="text" 
                       class="form-input" 
                       data-section="${sectionKey}" 
                       data-key="${key}" 
                       value="${value || ''}"
                       placeholder="Enter ${label}">
            </div>
        `;
    }).join('');

    return `
        <div class="form-section">
            <h3 class="form-section-title">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                    <polyline points="14 2 14 8 20 8"></polyline>
                </svg>
                ${title}
            </h3>
            <div class="form-grid">
                ${fields}
            </div>
        </div>
    `;
}

// Create Line Items Section
function createLineItemsSection(items) {
    const rows = items.map((item, index) => `
        <tr>
            <td><input type="text" data-section="line_items" data-index="${index}" data-key="product_name" value="${item.product_name || ''}" placeholder="Product name"></td>
            <td><input type="number" data-section="line_items" data-index="${index}" data-key="quantity" value="${item.quantity || 0}" placeholder="Quantity"></td>
            <td><input type="number" step="0.01" data-section="line_items" data-index="${index}" data-key="total_value" value="${item.total_value || 0}" placeholder="Total value"></td>
            <td><button class="remove-item-btn" onclick="removeLineItem(${index})">Remove</button></td>
        </tr>
    `).join('');

    return `
        <div class="form-section">
            <h3 class="form-section-title">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="8" y1="6" x2="21" y2="6"></line>
                    <line x1="8" y1="12" x2="21" y2="12"></line>
                    <line x1="8" y1="18" x2="21" y2="18"></line>
                    <line x1="3" y1="6" x2="3.01" y2="6"></line>
                    <line x1="3" y1="12" x2="3.01" y2="12"></line>
                    <line x1="3" y1="18" x2="3.01" y2="18"></line>
                </svg>
                Line Items
            </h3>
            <table class="line-items-table">
                <thead>
                    <tr>
                        <th>Product Name</th>
                        <th>Quantity</th>
                        <th>Total Value</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody id="lineItemsBody">
                    ${rows}
                </tbody>
            </table>
            <button class="add-item-btn" onclick="addLineItem()">+ Add Line Item</button>
        </div>
    `;
}

// Create Financials Section
function createFinancialsSection(financials) {
    const mainFields = `
        <div class="form-field">
            <label class="form-label">Total Bill</label>
            <input type="number" step="0.01" class="form-input" data-section="financials" data-key="total_bill" value="${financials.total_bill || 0}" placeholder="Total bill">
        </div>
        <div class="form-field">
            <label class="form-label">Mode of Payment</label>
            <input type="text" class="form-input" data-section="financials" data-key="mode_of_payment" value="${financials.mode_of_payment || ''}" placeholder="Payment mode">
        </div>
    `;

    const taxFields = financials.tax_details ? Object.entries(financials.tax_details).map(([key, value]) => `
        <div class="form-field">
            <label class="form-label">${key.toUpperCase()}</label>
            <input type="number" step="0.01" class="form-input" data-section="financials_tax" data-key="${key}" value="${value || 0}" placeholder="${key}">
        </div>
    `).join('') : '';

    return `
        <div class="form-section">
            <h3 class="form-section-title">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="12" y1="1" x2="12" y2="23"></line>
                    <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
                </svg>
                Financials
            </h3>
            <div class="form-grid">
                ${mainFields}
            </div>
            <h4 style="margin-top: 1.5rem; margin-bottom: 1rem; color: var(--dark);">Tax Details</h4>
            <div class="form-grid">
                ${taxFields}
            </div>
        </div>
    `;
}

// Add Line Item
function addLineItem() {
    const tbody = document.getElementById('lineItemsBody');
    const index = tbody.children.length;
    const row = document.createElement('tr');
    row.innerHTML = `
        <td><input type="text" data-section="line_items" data-index="${index}" data-key="product_name" value="" placeholder="Product name"></td>
        <td><input type="number" data-section="line_items" data-index="${index}" data-key="quantity" value="0" placeholder="Quantity"></td>
        <td><input type="number" step="0.01" data-section="line_items" data-index="${index}" data-key="total_value" value="0" placeholder="Total value"></td>
        <td><button class="remove-item-btn" onclick="removeLineItem(${index})">Remove</button></td>
    `;
    tbody.appendChild(row);
}

// Remove Line Item
function removeLineItem(index) {
    const tbody = document.getElementById('lineItemsBody');
    tbody.children[index].remove();
    // Reindex remaining rows
    Array.from(tbody.children).forEach((row, newIndex) => {
        row.querySelectorAll('input').forEach(input => {
            input.dataset.index = newIndex;
        });
        row.querySelector('button').setAttribute('onclick', `removeLineItem(${newIndex})`);
    });
}

// Collect Form Data
function collectFormData() {
    const formData = {
        company_details: {},
        invoice_info: {},
        vendor_details: {},
        buyer_details: {},
        line_items: [],
        financials: {
            total_bill: 0,
            mode_of_payment: '',
            tax_details: {}
        }
    };

    // Collect all inputs
    formContainer.querySelectorAll('input').forEach(input => {
        const section = input.dataset.section;
        const key = input.dataset.key;
        const value = input.type === 'number' ? parseFloat(input.value) || 0 : input.value;

        if (section === 'line_items') {
            const index = parseInt(input.dataset.index);
            if (!formData.line_items[index]) {
                formData.line_items[index] = {};
            }
            formData.line_items[index][key] = value;
        } else if (section === 'financials_tax') {
            formData.financials.tax_details[key] = value;
        } else if (section === 'financials') {
            formData.financials[key] = value;
        } else if (formData[section]) {
            formData[section][key] = value;
        }
    });

    return formData;
}

// Save Changes (API 3: Edit JSON)
async function saveChanges() {
    try {
        const editedData = collectFormData();

        // Call API 3: Edit JSON
        const response = await fetch(`${API_BASE_URL}/api/edit-json/${currentFileId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(editedData)
        });

        if (!response.ok) {
            throw new Error(`Save failed: ${response.statusText}`);
        }

        originalJson = editedData;
        showSuccess('Changes saved successfully!');

    } catch (error) {
        console.error('Save error:', error);
        alert(`Error saving changes: ${error.message}`);
    }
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

// Add animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
