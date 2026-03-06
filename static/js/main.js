// ═══════════════════════════════════════════════════════════════════════════
// CronoAula — Main JavaScript
// ═══════════════════════════════════════════════════════════════════════════

// ─── DateTime Display ──────────────────────────────────────────────────────
function updateDateTime() {
    const el = document.getElementById('currentDateTime');
    if (!el) return;

    const now = new Date();
    const options = {
        weekday: 'long',
        day: '2-digit',
        month: 'long',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    el.textContent = now.toLocaleDateString('pt-BR', options);
}

updateDateTime();
setInterval(updateDateTime, 60000);

// ─── Mobile Menu Toggle ──────────────────────────────────────────────────
const menuToggle = document.getElementById('menuToggle');
const sidebar = document.getElementById('sidebar');

if (menuToggle && sidebar) {
    menuToggle.addEventListener('click', () => {
        sidebar.classList.toggle('open');
    });

    // Close sidebar when clicking outside on mobile
    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 768 &&
            sidebar.classList.contains('open') &&
            !sidebar.contains(e.target) &&
            !menuToggle.contains(e.target)) {
            sidebar.classList.remove('open');
        }
    });
}

// ─── File Upload Drag & Drop ──────────────────────────────────────────────
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const filePreview = document.getElementById('filePreview');
const submitBtn = document.getElementById('submitBtn');
const uploadForm = document.getElementById('uploadForm');

if (dropZone && fileInput) {
    // Drag events
    ['dragenter', 'dragover'].forEach(event => {
        dropZone.addEventListener(event, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(event => {
        dropZone.addEventListener(event, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.remove('dragover');
        });
    });

    // Drop handler
    dropZone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            showFilePreview(files[0]);
        }
    });

    // Click to open file dialog
    dropZone.addEventListener('click', (e) => {
        if (e.target.tagName !== 'LABEL' && e.target.tagName !== 'BUTTON' && e.target.id !== 'removeFile') {
            fileInput.click();
        }
    });

    // File input change
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            showFilePreview(fileInput.files[0]);
        }
    });

    // Remove file
    const removeBtn = document.getElementById('removeFile');
    if (removeBtn) {
        removeBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            fileInput.value = '';
            hideFilePreview();
        });
    }
}

function showFilePreview(file) {
    const nameEl = document.getElementById('fileName');
    const sizeEl = document.getElementById('fileSize');
    const preview = document.getElementById('filePreview');
    const dropContent = document.querySelector('.drop-zone-content');
    const submit = document.getElementById('submitBtn');

    if (nameEl) nameEl.textContent = file.name;
    if (sizeEl) sizeEl.textContent = formatFileSize(file.size);
    if (preview) preview.style.display = 'flex';
    if (dropContent) dropContent.style.display = 'none';
    if (submit) submit.disabled = false;
}

function hideFilePreview() {
    const preview = document.getElementById('filePreview');
    const dropContent = document.querySelector('.drop-zone-content');
    const submit = document.getElementById('submitBtn');

    if (preview) preview.style.display = 'none';
    if (dropContent) dropContent.style.display = 'block';
    if (submit) submit.disabled = true;
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1048576).toFixed(1) + ' MB';
}

// ─── Timeline Animation ──────────────────────────────────────────────────
document.querySelectorAll('.timeline-item').forEach((item, index) => {
    item.style.setProperty('--index', index);
});

// ─── Auto-dismiss Flash Messages ──────────────────────────────────────────
document.querySelectorAll('.flash-message').forEach(msg => {
    setTimeout(() => {
        msg.style.opacity = '0';
        msg.style.transform = 'translateY(-10px)';
        setTimeout(() => msg.remove(), 300);
    }, 5000);
});

// ─── Smooth Progress Bar Animation on Load ────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.progress-bar').forEach(bar => {
        const width = bar.style.width;
        bar.style.width = '0%';
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                bar.style.width = width;
            });
        });
    });
});
