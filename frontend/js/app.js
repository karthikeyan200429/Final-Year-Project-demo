import { API_URL } from "./config.js";

// State
let currentUser = null;

// Helper function to make authenticated fetch requests
async function authenticatedFetch(url, options = {}) {
    const token = localStorage.getItem('token');
    const headers = options.headers || {};
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    if (!headers['Content-Type']) {
        headers['Content-Type'] = 'application/json';
    }
    
    return fetch(url, {
        ...options,
        headers
    });
}

// DOM Elements
document.addEventListener('DOMContentLoaded', async () => {
    // Inject Toast Container
    const toastContainer = document.createElement('div');
    toastContainer.className = 'toast-container';
    document.body.appendChild(toastContainer);

    // Inject Rename Modal
    createRenameModal();

    // Check Auth State on Load
    await checkAuthState();

    // Login Page Handler
    if (document.getElementById('auth-form')) {
        handleLoginPage();
    }

    // OCR Page Handler
    if (document.getElementById('ocr-form')) {
        handleOCRPage();
    }
    
    // Global Event Delegation
    document.body.addEventListener('click', (e) => {
        if (e.target.matches('.delete-btn')) {
            const id = e.target.dataset.id;
            deleteDocument(id);
        }
        if (e.target.matches('#logout-btn')) {
            e.preventDefault();
            handleLogout();
        }
    });

    // Update Navbar
    updateNavbar();
});

async function checkAuthState() {
    try {
        // Get token from localStorage
        const token = localStorage.getItem('token');
        if (!token) {
            currentUser = null;
            handleAuthStateChange(currentUser);
            return;
        }
        
        const response = await fetch(`${API_URL}/api/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            currentUser = { uid: data.uid };
        } else {
            // Token is invalid, clear it
            localStorage.removeItem('token');
            currentUser = null;
        }
    } catch (e) {
        currentUser = null;
    }
    handleAuthStateChange(currentUser);
}

function handleAuthStateChange(user) {
    const path = window.location.pathname.toLowerCase();
    const isLoginPage = path === '/login' || path.endsWith('/login.html') || path === '/';
    const isProtectedPage = path.includes('ocr') || path.includes('stored');

    const overlay = document.getElementById('auth-overlay');
    
    if (user) {
        if (isLoginPage) {
            window.location.href = '/ocr.html';
            return;
        }
        
        if (path.includes('stored') && document.querySelector('#documents-container')) {
             handleStoredPage();
        }
        
        if (overlay) overlay.remove();
    } else {
        if (isProtectedPage) {
            window.location.href = '/login.html';
            return;
        } else {
            if (overlay) overlay.remove();
        }
    }
    updateNavbar();
}

function showToast(message, type = 'success') {
    const container = document.querySelector('.toast-container');
    const toast = document.createElement('div');
    toast.className = `custom-toast ${type}`;
    toast.innerHTML = `
        <span class="toast-icon">${type === 'success' ? '✓' : '⚠'}</span>
        <span class="toast-msg">${message}</span>
    `;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function updateNavbar() {
    const navContainer = document.querySelector('.navbar-nav');
    if (!navContainer) return;

    const logoutBtn = document.getElementById('logout-btn');
    const loginBtn = document.getElementById('login-nav-btn');

    if (currentUser) {
        if (loginBtn) loginBtn.classList.add('d-none');
        
        if (!logoutBtn) {
            const li = document.createElement('a');
            li.className = 'nav-link btn btn-outline-danger ms-lg-3 px-4';
            li.href = '#';
            li.id = 'logout-btn';
            li.textContent = 'Logout';
            navContainer.appendChild(li);
        }
    } else {
        if (loginBtn) loginBtn.classList.remove('d-none');
        if (logoutBtn) logoutBtn.remove();
    }
}

async function handleLogout() {
    try {
        await fetch(`${API_URL}/api/logout`, {
            method: 'POST'
        });
        // Remove token from localStorage
        localStorage.removeItem('token');
        window.location.href = '/login.html';
    } catch (error) {
        console.error("Logout Error", error);
    }
}

function handleLoginPage() {
    const authForm = document.getElementById('auth-form');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const switchBtn = document.getElementById('auth-switch-btn');
    const title = document.getElementById('auth-title');
    const submitBtn = document.getElementById('auth-submit-btn');
    const errorAlert = document.getElementById('auth-error');

    let isLogin = true;

    switchBtn.addEventListener('click', (e) => {
        e.preventDefault();
        isLogin = !isLogin;
        title.textContent = isLogin ? 'Login' : 'Sign Up';
        submitBtn.textContent = isLogin ? 'Login' : 'Sign Up';
        switchBtn.textContent = isLogin ? 'Sign Up' : 'Login';
        switchBtn.previousSibling.textContent = isLogin ? "Don't have an account? " : "Already have an account? ";
        errorAlert.classList.add('d-none');
    });

    authForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = emailInput.value;
        const password = passwordInput.value;
        
        submitBtn.disabled = true;
        submitBtn.textContent = 'Please wait...';
        errorAlert.classList.add('d-none');

        const endpoint = isLogin ? '/api/login' : '/api/signup';

        try {
            const response = await fetch(`${API_URL}${endpoint}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password })
            });
            const data = await response.json();
            
            if (response.ok) {
                // Store token in localStorage
                localStorage.setItem('token', data.token);
                window.location.href = '/ocr.html';
            } else {
                throw new Error(data.error || 'Authentication failed');
            }
        } catch (error) {
            errorAlert.textContent = `Error: ${error.message}`;
            errorAlert.classList.remove('d-none');
            submitBtn.disabled = false;
            submitBtn.textContent = isLogin ? 'Login' : 'Sign Up';
        }
    });
}

document.addEventListener('DOMContentLoaded', async () => {
    const form = document.getElementById('ocr-form');
    if (!form) return;

    const fileInput = document.getElementById('file');
    const startExtractionBtn = document.getElementById('start-extraction-btn');
    const languageCheckboxes = document.getElementById('language-checkboxes');

    function validateExtractionReady() {
        const hasFile = fileInput.files.length > 0;
        const hasLanguage = document.querySelectorAll('.lang-checkbox:checked').length > 0;
        startExtractionBtn.disabled = !(hasFile && hasLanguage);
    }

    function renderLanguages(languages) {
        if (!languageCheckboxes) return;
        languageCheckboxes.innerHTML = '';

        // Search bar
        const searchWrap = document.createElement('div');
        searchWrap.className = 'w-100 mb-2';
        searchWrap.innerHTML = `
            <input type="text" id="lang-search" class="form-control form-control-sm"
                placeholder="Search language..." autocomplete="off"
                style="background:rgba(255,255,255,0.08);color:#fff;border-color:rgba(255,255,255,0.2);">
        `;
        languageCheckboxes.appendChild(searchWrap);

        // Grid container for cards
        const grid = document.createElement('div');
        grid.id = 'lang-grid';
        grid.className = 'd-flex flex-wrap gap-2';
        languageCheckboxes.appendChild(grid);

        function renderCards(list) {
            grid.innerHTML = '';
            list.forEach(lang => {
                const card = document.createElement('label');
                card.className = 'lang-card';
                card.htmlFor = `lang-${lang.code}`;
                card.title = 'Script: ' + lang.script;
                card.innerHTML = `
                    <input class="lang-checkbox" type="checkbox" id="lang-${lang.code}" value="${lang.code}"
                        style="display:none;">
                    <span class="lang-native">${lang.native}</span>
                    <span class="lang-label">${lang.label}</span>
                `;
                const cb = card.querySelector('input');
                if (lang.code === 'eng') {
                    cb.checked = true;
                    card.classList.add('selected');
                }
                card.addEventListener('click', (e) => {
                    e.preventDefault();
                    cb.checked = !cb.checked;
                    card.classList.toggle('selected', cb.checked);
                    validateExtractionReady();
                });
                grid.appendChild(card);
            });
        }

        renderCards(languages);

        document.getElementById('lang-search').addEventListener('input', function() {
            const q = this.value.toLowerCase();
            const filtered = languages.filter(l =>
                l.label.toLowerCase().includes(q) ||
                l.native.toLowerCase().includes(q) ||
                l.code.toLowerCase().includes(q)
            );
            renderCards(filtered);
        });
    }

    // Fetch languages dynamically from backend tessdata folder
    try {
        const { API_URL } = await import('./config.js');
        const res = await fetch(`${API_URL}/api/languages`);
        const data = await res.json();
        renderLanguages(data.languages || []);
    } catch (e) {
        console.error('Failed to load languages from API, using fallback', e);
        renderLanguages([
            { code: 'eng', label: 'English', native: 'English', script: 'Latin' },
            { code: 'hin', label: 'Hindi', native: 'हिंदी', script: 'Devanagari' },
        ]);
    }

    fileInput.addEventListener('change', validateExtractionReady);
    validateExtractionReady();
});

async function handleOCRPage() {
    const form = document.getElementById('ocr-form');
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        if (!currentUser) {
            alert("You must be logged in.");
            return;
        }

        // Collect selected languages
        const selectedLangs = Array.from(document.querySelectorAll('.lang-checkbox:checked'))
                                 .map(cb => cb.value);
        if (selectedLangs.length === 0) {
            showToast('Please select at least one language.', 'error');
            return;
        }

        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerText;
        submitBtn.innerHTML = 'Processing... <span class="spinner-border spinner-border-sm"></span>';
        submitBtn.disabled = true;

        const formData = new FormData(form);
        // Send language selection to backend
        formData.append('languages', JSON.stringify(selectedLangs));

        const customName = 'Document_' + new Date().toISOString().split('T')[0] + '_' + Date.now();
        
        try {
            // 1. Process File via Backend
            const ocrResponse = await fetch(`${API_URL}/ocr`, {
    method: 'POST',
    credentials: 'include',
    body: formData
            });

            const data = await ocrResponse.json();
            
            if (ocrResponse.ok) {
                // 2. Save Metadata to Local DB
                const dbResponse = await authenticatedFetch(`${API_URL}/api/documents`, {
                    method: 'POST',
                    body: JSON.stringify({
                        display_name: customName,
                        file_name: data.file_name,
                        extracted_text: data.extracted_text,
                        ocr_data: data.ocr_data,
                        pdf_path: data.pdf_path,
                        image_path: data.file_name,
                        language: data.language
                    })
                });
                
                const dbData = await dbResponse.json();
                
                if (dbResponse.ok) {
                    data.doc_id = dbData.doc_id;
                    data.display_name = customName;
                    renderResult(data);
                } else {
                    showToast(dbData.error || 'Failed to save to database', 'error');
                }
            } else {
                showToast(data.error || 'Extraction failed', 'error');
            }
        } catch (error) {
            console.error('OCR Fetch Error:', error);
            showToast('Connection error. Is the backend running?', 'error');
        } finally {
            submitBtn.innerText = originalText;
            submitBtn.disabled = false;
        }
    });
}

function renderResult(data) {
    const resultSection = document.querySelector('#result-section');
    if (!resultSection) return;
    
    // Generate Entities HTML
    let entitiesHtml = '';
    if (data.entities && (data.entities.dates?.length || data.entities.phones?.length || data.entities.amounts?.length || data.entities.emails?.length)) {
        const buildBadges = (title, items, color) => {
            if (!items || items.length === 0) return '';
            return `<div class="mb-2"><small class="text-muted d-block mb-1">${title}</small>` + 
                   items.map(item => `<span class="badge bg-${color} me-1 mb-1">${item}</span>`).join('') + 
                   `</div>`;
        };
        
        entitiesHtml = `
            <div class="mt-3 p-3 border border-secondary rounded bg-dark bg-opacity-25">
                <h6 class="text-white mb-2">Automated NLP Insights</h6>
                <div class="row">
                    <div class="col-sm-6">
                        ${buildBadges('Dates Found', data.entities.dates, 'info')}
                        ${buildBadges('Contact/Phone', data.entities.phones, 'success')}
                    </div>
                    <div class="col-sm-6">
                        ${buildBadges('Financial Amounts', data.entities.amounts, 'warning text-dark')}
                        ${buildBadges('Emails', data.entities.emails, 'primary')}
                    </div>
                </div>
            </div>
        `;
    }

    resultSection.innerHTML = `
        <div class="glass-panel h-100 ${data.ocr_data?.length ? 'has-ocr-data' : ''}">
            <div class="d-flex justify-content-between align-items-center mb-3">
                <div class="d-flex flex-column gap-1">
                    <div class="d-flex align-items-center gap-2">
                        <h4 class="text-white mb-0" id="current-doc-title">${data.display_name || data.file_name}</h4>
                        <button class="btn btn-sm btn-outline-warning border-0 p-1" onclick="initiateRename('${data.doc_id}', '${data.display_name || data.file_name}')">
                            <small>✎</small>
                        </button>
                    </div>
                </div>
               ${data.pdf_url ? `
                <a href="${API_URL}${data.pdf_url}" class="btn btn-primary btn-sm" target="_blank">
                    Download PDF Report
                </a>` : ''}
            </div>
            
            <div id="ocr-view-container">
                <form id="update-form" data-id="${data.doc_id}" data-filename="${data.file_name}" data-pdf="${data.pdf_path}" data-lang="${data.language}">
                    <div class="row" style="height: 400px;">
                        <!-- Original Image Column -->
                        <div class="col-md-6 h-100 mb-3 mb-md-0">
                            <div class="h-100 border border-secondary rounded overflow-hidden p-2 bg-dark bg-opacity-25 d-flex align-items-center justify-content-center">
                                ${data.image_url ? 
                                    (data.image_url.toLowerCase().endsWith('.pdf') ?
                                        `<iframe src="${API_URL}${data.image_url}" width="100%" height="100%" style="border: none;"></iframe>` : 
                                        `<img src="${API_URL}${data.image_url}" class="img-fluid" style="object-fit: contain; max-height: 100%;" alt="Original Scan">` 
                                    )
                                    : '<span class="text-muted">No Image Available</span>'}
                            </div>
                            <small class="text-muted text-center d-block mt-1">Original Upload</small>
                        </div>
                        <!-- Extracted Text Column -->
                        <div class="col-md-6 h-100">
                            <textarea name="extracted_text" class="form-control h-100 border border-secondary text-white" style="resize: none; background: rgba(0,0,0,0.2); font-family: monospace;">${data.extracted_text}</textarea>
                            <small class="text-muted text-center d-block mt-1">Editable Extracted Text</small>
                        </div>
                    </div>
                    ${entitiesHtml}
                    <div class="mt-4 d-flex justify-content-end align-items-center flex-wrap gap-2">
                        <input type="file" id="append-file-input" class="d-none" accept=".png,.jpg,.jpeg,.pdf">
                        <button type="button" class="btn btn-info px-4 text-white" id="append-page-btn">Append Another Page</button>
                        <button type="submit" class="btn btn-warning px-4">Save Changes</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    // Professional Review Mode has been removed
    
    const updateForm = document.getElementById('update-form');
    const textArea = updateForm.querySelector('textarea');
    
    // Append Logic
    const appendBtn = document.getElementById('append-page-btn');
    const appendInput = document.getElementById('append-file-input');
    
    appendBtn.addEventListener('click', () => {
        appendInput.click();
    });
    
    appendInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (!file) return;
        
        const originalText = appendBtn.innerText;
        appendBtn.innerHTML = 'Extracting... <span class="spinner-border spinner-border-sm"></span>';
        appendBtn.disabled = true;
        
        const formData = new FormData();
        formData.append('file', file);
        formData.append('user_id', currentUser.id);

        // Gather languages
        const selectedLangs = Array.from(document.querySelectorAll('.lang-checkbox:checked'))
                                 .map(cb => cb.value);
        formData.append('languages', JSON.stringify(selectedLangs));
        formData.append('language', data.language); // Keep using the original language selection
        
        try {
            const response = await fetch(`${API_URL}/ocr`, {
                method: 'POST',
                body: formData
            });
            const appendData = await response.json();
            
            if(response.ok) {
                const separator = `\n\n--- Appended Sub-Page ---\n\n`;
                textArea.value += separator + appendData.extracted_text;
                
                showToast("New text appended successfully. Don't forget to save!");
            } else {
                showToast(appendData.error || "Failed to append page", 'error');
            }
        } catch(err) {
            console.error(err);
            showToast("Connection error while appending page", 'error');
        } finally {
            appendBtn.innerText = originalText;
            appendBtn.disabled = false;
            appendInput.value = ''; // Reset input to allow consecutive selections
        }
    });

    updateForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const docId = updateForm.dataset.id;
        const text = textArea.value;
        const fileName = updateForm.dataset.filename;
        const pdfPath = updateForm.dataset.pdf;
        const lang = updateForm.dataset.lang;
        
        await updateText(docId, text, fileName, pdfPath, lang);
    });
}

async function updateText(docId, text, fileName, pdfPath, lang) {
    if (!currentUser) return;

    // First update the PDF with the backend regenerate endpoint
    const formData = new FormData();
    formData.append('extracted_text', text);
    formData.append('file_name', fileName);
    formData.append('pdf_path', pdfPath);
    formData.append('language', lang);
    
    try {
        const resRegen = await fetch(`${API_URL}/update_text`, {
            method: 'POST',
            body: formData
        });
        
        if (!resRegen.ok) {
            throw new Error('PDF regeneration failed');
        }

        // Now save to local database
        const resDb = await authenticatedFetch(`${API_URL}/api/documents/${docId}`, {
            method: 'PUT',
            body: JSON.stringify({ extracted_text: text })
        });
        
        if (!resDb.ok) throw new Error('Database update failed');
        
        showToast('Successfully updated and saved');
    } catch (error) {
        console.error('Update Fetch Error:', error);
        showToast('Update failed. Try again.', 'error');
    }
}

async function handleStoredPage() {
    const container = document.querySelector('#documents-container');
    if (!container) return;
    
    if (!currentUser) {
        container.innerHTML = `
            <div class="col-12 text-center py-5">
                <p class="display-6 text-muted">Please log in to view your documents.</p>
                <a href="/login.html" class="btn btn-primary mt-3">Go to Login</a>
            </div>
        `;
        return;
    }

    try {
        const response = await authenticatedFetch(`${API_URL}/api/documents`)
        
        if (!response.ok) {
            throw new Error('Failed to fetch documents');
        }
        
        const data = await response.json();
        const documents = data.documents;

        if (!documents || documents.length === 0) {
            container.innerHTML = `
                <div class="col-12 text-center py-5">
                    <p class="display-6 text-muted">No documents found.</p>
                    <a href="/ocr.html" class="btn btn-primary mt-3">Scan First Document</a>
                </div>
            `;
            return;
        }

        container.innerHTML = documents.map(doc => {
            const pdfUrl = doc.pdf_path ? `/save_pdf/${doc.pdf_path}` : null;
            
            return `
            <div class="col-md-6 col-lg-4">
                <div class="doc-card h-100 d-flex flex-column">
                    <div class="mb-3 d-flex justify-content-between align-items-start">
                        <div class="d-flex gap-2 align-items-center">
                            <input type="checkbox" class="form-check-input doc-checkbox" value="${doc.id}">
                            <span class="badge bg-primary bg-opacity-25 text-primary border border-primary p-2">${doc.language}</span>
                        </div>
                        <small class="text-muted">${doc.created_at ? new Date(doc.created_at).toLocaleDateString() : 'Unknown Date'}</small>
                    </div>
                    
                    <h5 class="text-white text-truncate mb-1" title="${doc.display_name || doc.file_name}">
                        ${doc.display_name || doc.file_name}
                    </h5>
                    <div class="mb-3">
                        <button class="btn btn-sm btn-link text-warning text-decoration-none p-0" onclick="initiateRename('${doc.id}', '${doc.display_name || doc.file_name}')">
                            <small>Rename</small>
                        </button>
                    </div>
                    
                    <div class="mt-auto pt-3 border-top border-secondary d-flex gap-2">
                       <button class="btn btn-outline-danger flex-grow-1 hover-btn delete-btn" data-id="${doc.id}">
                            Delete
                        </button>
                        ${pdfUrl ? `
                        <a href="${pdfUrl}" class="btn btn-outline-light flex-grow-1 hover-btn" target="_blank">
                            PDF
                        </a>` : ''}
                    </div>
                </div>
            </div>
        `}).join('');
        
        document.querySelectorAll('.doc-checkbox').forEach(cb => {
            cb.addEventListener('change', updateDeleteButtonState);
        });
        
    } catch (e) {
        console.error('Error loading documents:', e);
        container.innerHTML = `
            <div class="col-12 text-center py-5">
                <p class="text-danger">Failed to load documents. Please try refreshing the page.</p>
                <p class="text-muted small">Error: ${e.message || 'Unknown error'}</p>
            </div>
        `;
    }
}

async function deleteDocument(id, reload = true) {
    if (reload && !confirm('Are you sure?')) return; 
    if (!currentUser) return; 

    try {
        const response = await authenticatedFetch(`${API_URL}/api/documents/${id}`, { method: 'DELETE' });
        
        if (response.ok) {
            if (reload) location.reload();
        } else {
            throw new Error('Delete failed');
        }
    } catch (e) {
        console.error(e);
        if (reload) alert('Error deleting');
        throw e;
    }
}

// Bulk Actions
window.toggleSelectAll = function() {
    const selectAllCb = document.getElementById('selectAll');
    const checkboxes = document.querySelectorAll('.doc-checkbox');
    checkboxes.forEach(cb => cb.checked = selectAllCb.checked);
    updateDeleteButtonState();
}

window.updateDeleteButtonState = function() {
    const checkboxes = document.querySelectorAll('.doc-checkbox:checked');
    const deleteBtn = document.getElementById('deleteSelectedBtn');
    const selectAllCb = document.getElementById('selectAll');
    
    if (checkboxes.length > 0) {
        deleteBtn.style.display = 'block';
        deleteBtn.textContent = `Delete Selected (${checkboxes.length})`;
    } else {
        deleteBtn.style.display = 'none';
    }
    
    const allCheckboxes = document.querySelectorAll('.doc-checkbox');
    if (checkboxes.length === allCheckboxes.length && allCheckboxes.length > 0) {
        selectAllCb.checked = true;
        selectAllCb.indeterminate = false;
    } else if (checkboxes.length > 0) {
        selectAllCb.checked = false;
        selectAllCb.indeterminate = true;
    } else {
        selectAllCb.checked = false;
        selectAllCb.indeterminate = false;
    }
}

window.deleteSelected = async function() {
    const checkboxes = document.querySelectorAll('.doc-checkbox:checked');
    const ids = Array.from(checkboxes).map(cb => cb.value);
    
    if (ids.length === 0) return;
    
    if (!confirm(`Delete ${ids.length} documents?`)) return;
    
    try {
        await Promise.all(ids.map(id => deleteDocument(id, false)));
        location.reload();
    } catch(e) {
        console.error(e);
        alert('Some documents failed to delete.');
        location.reload();
    }
}

function createRenameModal() {
    if (document.getElementById('rename-modal-overlay')) return;
    
    const modalHTML = `
        <div id="rename-modal-overlay" class="custom-modal-overlay">
            <div class="custom-modal">
                <div class="modal-header">
                    <h3>Rename Document</h3>
                </div>
                <div class="modal-body">
                    <label class="form-label">New Name</label>
                    <input type="text" id="rename-input" class="form-control" placeholder="Enter name...">
                </div>
                <div class="modal-footer">
                    <button id="rename-cancel" class="btn btn-ghost">Cancel</button>
                    <button id="rename-save" class="btn btn-primary">Save Name</button>
                </div>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', modalHTML);

    document.getElementById('rename-cancel').onclick = hideRenameModal;
    document.getElementById('rename-modal-overlay').onclick = (e) => {
        if (e.target.id === 'rename-modal-overlay') hideRenameModal();
    };
}

function showRenameModal(currentName, onSave) {
    const overlay = document.getElementById('rename-modal-overlay');
    const input = document.getElementById('rename-input');
    const saveBtn = document.getElementById('rename-save');
    
    input.value = currentName;
    overlay.classList.add('active');
    input.focus();
    input.select();

    saveBtn.onclick = () => {
        const newName = input.value.trim();
        if (newName && newName !== currentName) {
            onSave(newName);
        }
        hideRenameModal();
    };

    input.onkeydown = (e) => {
        if (e.key === 'Enter') saveBtn.click();
        if (e.key === 'Escape') hideRenameModal();
    };
}

function hideRenameModal() {
    document.getElementById('rename-modal-overlay').classList.remove('active');
}

window.initiateRename = async function(id, currentName) {
    showRenameModal(currentName, async (newName) => {
        try {
            const response = await authenticatedFetch(`${API_URL}/api/documents/${id}`, {
                method: 'PUT',
                body: JSON.stringify({ display_name: newName })
            });
            
            if (response.ok) {
                showToast('Document renamed successfully');
                updateUIAfterRename(id, newName);
            } else {
                throw new Error('Rename failed');
            }
        } catch (error) {
            console.error('Rename Error:', error);
            showToast('Failed to rename document', 'error');
        }
    });
}

function updateUIAfterRename(id, newName) {
    const resultTitle = document.getElementById('current-doc-title');
    const resultForm = document.getElementById('update-form');
    // Ensure we are comparing as strings since dataset properties are always strings and we pass back string id from JS
    if (resultTitle && resultForm && String(resultForm.dataset.id) === String(id)) {
        resultTitle.textContent = newName;
    }

    const docCards = document.querySelectorAll('.doc-card');
    docCards.forEach(card => {
        const deleteBtn = card.querySelector('.delete-btn');
        if (deleteBtn && String(deleteBtn.dataset.id) === String(id)) {
            const h5 = card.querySelector('h5');
            if (h5) {
                h5.textContent = newName;
                h5.title = newName;
            }
            const renameBtn = card.querySelector('button[onclick*="initiateRename"]');
            if (renameBtn) {
                renameBtn.setAttribute('onclick', `initiateRename('${id}', '${newName}')`);
            }
        }
    });
}

window.handleStoredPage = handleStoredPage;
window.deleteDocument = deleteDocument;


