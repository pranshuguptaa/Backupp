// Edit Page JavaScript
const API_BASE_URL = 'http://localhost:8000';

// State
let currentFileId = null;
let originalJson = null;

// DOM Elements
const formContainer = document.getElementById('formContainer');
const saveBtn = document.getElementById('saveBtn');
const currentFileIdSpan = document.getElementById('currentFileId');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Initialize theme
    initializeTheme();

    // Setup theme toggle
    const themeToggle = document.getElementById('themeToggle');
    themeToggle.addEventListener('click', toggleTheme);

    // Setup navigation buttons (in action bar)
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    const searchInvoiceBtn = document.getElementById('searchInvoiceBtn');
    const searchInvoiceId = document.getElementById('searchInvoiceId');

    prevBtn.addEventListener('click', navigateToPrevious);
    nextBtn.addEventListener('click', navigateToNext);
    searchInvoiceBtn.addEventListener('click', navigateToId);
    searchInvoiceId.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') navigateToId();
    });
    // Get file ID from URL parameter (support both 'id' and 'fileId' for compatibility)
    const urlParams = new URLSearchParams(window.location.search);
    currentFileId = urlParams.get('id') || urlParams.get('fileId');

    if (!currentFileId) {
        formContainer.innerHTML = `
            <div style="text-align: center; padding: 3rem;">
                <p style="color: #ef4444; font-size: 1.125rem;">No file ID provided</p>
                <button class="btn btn-primary" onclick="window.location.href='/'" style="margin-top: 1rem;">
                    Go to Upload Page
                </button>
            </div>
        `;
        return;
    }

    // Setup event listeners
    saveBtn.addEventListener('click', saveChanges);

    // Load invoice data
    fetchInvoiceData();
});

// Fetch Invoice Data
async function fetchInvoiceData() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/get-json/${currentFileId}`);

        if (!response.ok) {
            throw new Error(`Failed to fetch invoice: ${response.statusText}`);
        }

        const jsonData = await response.json();
        originalJson = jsonData;

        // Display form
        displayForm(jsonData);

    } catch (error) {
        console.error('Fetch error:', error);
        formContainer.innerHTML = `
            <div style="text-align: center; padding: 3rem;">
                <p style="color: #ef4444; font-size: 1.125rem;">Error loading invoice: ${error.message}</p>
                <button class="btn btn-primary" onclick="window.location.href='/'" style="margin-top: 1rem;">
                    Back to Upload
                </button>
            </div>
        `;
    }
}

// Display Form
function displayForm(data) {
    currentFileIdSpan.textContent = currentFileId;
    formContainer.innerHTML = generateForm(data);
}

// Generate Form HTML
function generateForm(data) {
    let html = '';

    if (data.company_details) {
        html += createFormSection('Company Details', data.company_details, 'company_details');
    }

    if (data.invoice_info) {
        html += createFormSection('Invoice Information', data.invoice_info, 'invoice_info');
    }

    if (data.vendor_details) {
        html += createFormSection('Vendor Details', data.vendor_details, 'vendor_details');
    }

    if (data.buyer_details) {
        html += createFormSection('Buyer Details', data.buyer_details, 'buyer_details');
    }

    if (data.line_items && Array.isArray(data.line_items)) {
        html += createLineItemsSection(data.line_items);
    }

    if (data.financials) {
        html += createFinancialsSection(data.financials);
    }

    return html;
}

// Create Form Section
function createFormSection(title, data, sectionKey) {
    const fields = Object.entries(data).map(([key, value]) => {
        const label = key.replace(/_/g, ' ');
        const displayValue = (typeof value === 'object' && value !== null)
            ? JSON.stringify(value).replace(/"/g, '&quot;')
            : (value || '');

        return `
            <div class="form-field">
                <label class="form-label">${label}</label>
                <input type="text" 
                       class="form-input" 
                       data-section="${sectionKey}" 
                       data-key="${key}" 
                       value="${displayValue}"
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

// Line Item Functions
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

function removeLineItem(index) {
    const tbody = document.getElementById('lineItemsBody');
    tbody.children[index].remove();
    // Reindex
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

// Save Changes
async function saveChanges() {
    try {
        const editedData = collectFormData();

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

// Show Success
function showSuccess(message) {
    // Create full-screen success overlay
    const overlay = document.createElement('div');
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        background: linear-gradient(135deg, #10b981, #059669);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        z-index: 10000;
        animation: fadeIn 0.3s ease;
    `;

    overlay.innerHTML = `
        <svg width="100" height="100" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" style="margin-bottom: 2rem; animation: scaleIn 0.5s ease;">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
            <polyline points="22 4 12 14.01 9 11.01"></polyline>
        </svg>
        <h1 style="color: white; font-size: 3rem; margin: 0 0 1rem 0; font-weight: 700; text-align: center;">${message}</h1>
        <p style="color: rgba(255, 255, 255, 0.95); font-size: 1.25rem; margin: 0;">Redirecting to upload page...</p>
    `;

    document.body.appendChild(overlay);

    // Redirect to upload page after 2 seconds
    setTimeout(() => {
        window.location.href = '/';
    }, 2000);
}

// Navigation Functions
function navigateToPrevious() {
    if (currentFileId && currentFileId > 1) {
        const prevId = parseInt(currentFileId) - 1;
        window.location.href = `/edit/?id=${prevId}`;
    } else {
        alert('No previous file available');
    }
}

function navigateToNext() {
    if (currentFileId) {
        const nextId = parseInt(currentFileId) + 1;
        // Try to load next file
        window.location.href = `/edit/?id=${nextId}`;
    }
}

function navigateToId() {
    const invoiceId = document.getElementById('searchInvoiceId').value;

    if (!invoiceId || invoiceId < 1) {
        alert('Please enter a valid invoice ID');
        return;
    }

    window.location.href = `/edit/?id=${invoiceId}`;
}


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
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    @keyframes scaleIn {
        from { transform: scale(0); opacity: 0; }
        to { transform: scale(1); opacity: 1; }
    }
`;
document.head.appendChild(style);
