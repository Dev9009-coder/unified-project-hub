// AI Code Generator JavaScript - English Version

let generatedCode = '';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    setupExamplePrompts();
});

function setupEventListeners() {
    const generateBtn = document.getElementById('generateBtn');
    const copyBtn = document.getElementById('copyBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    const runBtn = document.getElementById('runBtn');

    generateBtn.addEventListener('click', generateCode);
    copyBtn.addEventListener('click', copyCode);
    downloadBtn.addEventListener('click', downloadCode);
    runBtn.addEventListener('click', runCode);
}

function setupExamplePrompts() {
    const exampleChips = document.querySelectorAll('.example-chip');
    exampleChips.forEach(chip => {
        chip.addEventListener('click', () => {
            document.getElementById('promptInput').value = chip.textContent;
        });
    });
}

async function generateCode() {
    const promptInput = document.getElementById('promptInput');
    const prompt = promptInput.value.trim();

    if (!prompt) {
        showError('Please enter a prompt');
        return;
    }

    // Show loading
    setLoading(true);
    hideMessages();

    try {
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ prompt })
        });

        const data = await response.json();

        if (data.success) {
            generatedCode = data.code;
            document.getElementById('codeOutput').value = generatedCode;
            updateCodeStats(generatedCode);
            showSuccess('Code generated successfully!');
            enableCodeActions();
        } else {
            showError(data.error || 'Failed to generate code');
        }
    } catch (error) {
        showError('Failed to connect to server: ' + error.message);
    } finally {
        setLoading(false);
    }
}

function updateCodeStats(code) {
    const lines = code.split('\n').length;
    const chars = code.length;
    const statsDiv = document.getElementById('codeStats');
    statsDiv.textContent = `${lines} lines • ${chars} characters`;
}

function copyCode() {
    const codeOutput = document.getElementById('codeOutput');

    if (!generatedCode) {
        showError('No code to copy');
        return;
    }

    navigator.clipboard.writeText(generatedCode).then(() => {
        const copyBtn = document.getElementById('copyBtn');
        const originalHTML = copyBtn.innerHTML;
        copyBtn.innerHTML = '<svg class="icon" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path></svg> Copied!';
        copyBtn.style.background = 'linear-gradient(135deg, #10b981 0%, #059669 100%)';
        copyBtn.style.color = 'white';

        setTimeout(() => {
            copyBtn.innerHTML = originalHTML;
            copyBtn.style.background = '';
            copyBtn.style.color = '';
        }, 2000);
    }).catch(err => {
        showError('Failed to copy: ' + err.message);
    });
}

async function downloadCode() {
    if (!generatedCode) {
        showError('No code to download');
        return;
    }

    try {
        const blob = new Blob([generatedCode], { type: 'text/html' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `ai-generated-${Date.now()}.html`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        showSuccess('File downloaded successfully!');
    } catch (error) {
        showError('Failed to download: ' + error.message);
    }
}

function runCode() {
    if (!generatedCode) {
        showError('No code to run');
        return;
    }

    const previewFrame = document.getElementById('previewFrame');
    const previewDoc = previewFrame.contentDocument || previewFrame.contentWindow.document;

    previewDoc.open();
    previewDoc.write(generatedCode);
    previewDoc.close();

    // Show refresh button
    document.getElementById('refreshPreview').style.display = 'block';

    // Scroll to preview
    document.getElementById('previewSection').scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });

    showSuccess('Code is running in preview!');
}

function setLoading(isLoading) {
    const generateBtn = document.getElementById('generateBtn');
    const loading = document.getElementById('loading');

    if (isLoading) {
        generateBtn.disabled = true;
        generateBtn.innerHTML = '<div class="spinner" style="width: 20px; height: 20px; border-width: 2px;"></div> Generating...';
        loading.classList.add('active');
    } else {
        generateBtn.disabled = false;
        generateBtn.innerHTML = '<svg class="icon" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg> Generate Code';
        loading.classList.remove('active');
    }
}

function enableCodeActions() {
    document.getElementById('copyBtn').disabled = false;
    document.getElementById('downloadBtn').disabled = false;
    document.getElementById('runBtn').disabled = false;
}

function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = '❌ ' + message;
    errorDiv.classList.add('active');

    setTimeout(() => {
        errorDiv.classList.remove('active');
    }, 5000);
}

function showSuccess(message) {
    const successDiv = document.getElementById('successMessage');
    successDiv.textContent = '✅ ' + message;
    successDiv.classList.add('active');

    setTimeout(() => {
        successDiv.classList.remove('active');
    }, 3000);
}

function hideMessages() {
    document.getElementById('errorMessage').classList.remove('active');
    document.getElementById('successMessage').classList.remove('active');
}

// Refresh preview button
document.addEventListener('DOMContentLoaded', () => {
    const refreshBtn = document.getElementById('refreshPreview');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', () => {
            if (generatedCode) {
                runCode();
            }
        });
    }
});
