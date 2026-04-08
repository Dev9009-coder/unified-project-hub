// Prompt2Flutter - Frontend JavaScript (Two-Stage Workflow)

let currentGenerationId = null;
let isGenerating = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    setupQuickPrompts();
});

function setupEventListeners() {
    document.getElementById('generateBtn').addEventListener('click', handleGenerate);
    document.getElementById('buildApkBtn').addEventListener('click', handleBuildApk);
    document.getElementById('buildWebBtn').addEventListener('click', handleBuildWeb);
    document.getElementById('clearLogs').addEventListener('click', clearLogs);
    document.getElementById('previewBtn').addEventListener('click', handlePreview);
    document.getElementById('downloadZipBtn').addEventListener('click', handleDownloadZip);
    document.getElementById('downloadApkBtn').addEventListener('click', handleDownloadApk);
}

function setupQuickPrompts() {
    document.querySelectorAll('.chip').forEach(chip => {
        chip.addEventListener('click', () => {
            const prompt = chip.getAttribute('data-prompt');
            document.getElementById('prompt').value = prompt;
        });
    });
}

async function handleGenerate() {
    if (isGenerating) {
        addLog('Already generating. Please wait...', 'warning');
        return;
    }

    const prompt = document.getElementById('prompt').value.trim();
    const category = document.getElementById('category').value;

    if (!prompt) {
        addLog('Please enter a prompt describing your app', 'error');
        return;
    }

    // Clear previous logs and hide actions
    clearLogs();
    hideActionsPanel();
    hideBuildActions();

    // Set generating state
    isGenerating = true;
    setButtonState('generateBtn', true, 'Generating Code...');
    setBuildStatus('building', '🤖 Generating Flutter code with Groq AI...');

    try {
        addLog(`[Stage 1] Generating Flutter code...`, 'info');
        addLog(`Category: ${category}`, 'info');
        addLog(`Using Groq AI (LLaMA 3.3 70B)`, 'info');

        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ prompt, category })
        });

        const data = await response.json();

        if (data.status === 'success') {
            currentGenerationId = data.id;

            addLog(`✓ Code generated successfully!`, 'success');
            addLog(`✓ Project: ${data.project_name}`, 'success');
            addLog(`✓ Files created: ${data.files_count}`, 'success');
            addLog(`✓ Saved to: generated_apps/${data.id}/${data.project_name}`, 'success');

            setBuildStatus('success', '✅ Code generation complete!');

            // Show build buttons and actions panel
            showBuildActions();
            showActionsPanel(data);

            addLog(`\n📌 Next: Click "Build APK" to create Android app`, 'info');
            addLog(`   Or download source ZIP directly`, 'info');

        } else {
            addLog(`❌ Error: ${data.message}`, 'error');
            setBuildStatus('error', '❌ Generation failed');
        }

    } catch (error) {
        addLog(`❌ Network error: ${error.message}`, 'error');
        setBuildStatus('error', '❌ Connection failed');
    } finally {
        isGenerating = false;
        setButtonState('generateBtn', false, 'Generate Code');
    }
}

async function handleBuildApk() {
    if (!currentGenerationId) {
        addLog('❌ No project to build', 'error');
        return;
    }

    setButtonState('buildApkBtn', true, 'Building APK...');
    setBuildStatus('building', '📦 Building APK (2-5 minutes)...');
    addLog(`\n[Stage 2] Building Android APK...`, 'info');
    addLog(`This will take 2-5 minutes. Please wait...`, 'warning');

    try {
        const response = await fetch(`/api/build_apk/${currentGenerationId}`, {
            method: 'POST'
        });

        const data = await response.json();

        if (data.status === 'success') {
            addLog(`✓ APK built successfully!`, 'success');
            addLog(`✓ APK ready for download`, 'success');
            setBuildStatus('success', '✅ APK Build Complete!');

            // Enable APK download button
            document.getElementById('downloadApkBtn').disabled = false;

        } else {
            addLog(`❌ APK build failed: ${data.message}`, 'error');
            addLog(`💡 You can still download the source code ZIP`, 'info');
            setBuildStatus('error', '❌ APK Build Failed');
        }

    } catch (error) {
        addLog(`❌ Build error: ${error.message}`, 'error');
        setBuildStatus('error', '❌ Build Failed');
    } finally {
        setButtonState('buildApkBtn', false, 'Build APK');
    }
}

async function handleBuildWeb() {
    if (!currentGenerationId) {
        addLog('❌ No project to build', 'error');
        return;
    }

    setButtonState('buildWebBtn', true, 'Building Web...');
    addLog(`\n[Stage 2] Building web preview...`, 'info');

    try {
        const response = await fetch(`/api/build_web/${currentGenerationId}`, {
            method: 'POST'
        });

        const data = await response.json();

        if (data.status === 'success') {
            addLog(`✓ Web preview built successfully!`, 'success');
            setBuildStatus('success', '✅ Web Preview Ready!');

            // Enable preview button
            document.getElementById('previewBtn').disabled = false;

        } else {
            addLog(`❌ Web build failed: ${data.message}`, 'error');
            setBuildStatus('error', '❌ Web Build Failed');
        }

    } catch (error) {
        addLog(`❌ Build error: ${error.message}`, 'error');
        setBuildStatus('error', '❌ Build Failed');
    } finally {
        setButtonState('buildWebBtn', false, 'Build Web');
    }
}

function handlePreview() {
    if (!currentGenerationId) return;

    const previewUrl = `/preview/${currentGenerationId}/`;
    window.open(previewUrl, '_blank');
    addLog(`Opening preview in new tab...`, 'info');
}

function handleDownloadZip() {
    if (!currentGenerationId) return;

    const zipUrl = `/api/download_zip/${currentGenerationId}`;
    window.location.href = zipUrl;
    addLog(`Downloading source code ZIP...`, 'info');
}

function handleDownloadApk() {
    if (!currentGenerationId) return;

    const apkUrl = `/api/download_apk/${currentGenerationId}`;
    window.location.href = apkUrl;
    addLog(`Downloading APK...`, 'info');
}

function addLog(message, type = 'info') {
    const logsContainer = document.getElementById('buildLogs');

    // Remove placeholder if present
    const placeholder = logsContainer.querySelector('.log-placeholder');
    if (placeholder) {
        placeholder.remove();
    }

    // Create log entry
    const logEntry = document.createElement('div');
    logEntry.className = `log-entry log-${type}`;
    logEntry.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;

    logsContainer.appendChild(logEntry);

    // Auto-scroll to bottom
    logsContainer.scrollTop = logsContainer.scrollHeight;
}

function clearLogs() {
    const logsContainer = document.getElementById('buildLogs');
    logsContainer.innerHTML = `
        <div class="log-placeholder">
            <svg class="placeholder-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="12" y1="16" x2="12" y2="12"></line>
                <line x1="12" y1="8" x2="12.01" y2="8"></line>
            </svg>
            <p>Build logs will appear here</p>
        </div>
    `;
}

function setBuildStatus(state, message) {
    const statusDiv = document.getElementById('buildStatus');
    statusDiv.className = `build-status ${state} active`;
    statusDiv.textContent = message;
}

function setButtonState(buttonId, disabled, text) {
    const button = document.getElementById(buttonId);
    button.disabled = disabled;

    if (disabled && text.includes('...')) {
        button.innerHTML = `<div class="spinner"></div> ${text}`;
    } else {
        // Restore original icon based on button
        const icons = {
            'generateBtn': '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"></path></svg>',
            'buildApkBtn': '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>',
            'buildWebBtn': '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="10"></circle></svg>'
        };
        button.innerHTML = `${icons[buttonId] || ''} ${text}`;
    }
}

function showBuildActions() {
    document.getElementById('buildActions').style.display = 'block';
}

function hideBuildActions() {
    document.getElementById('buildActions').style.display = 'none';
}

function showActionsPanel(data) {
    const panel = document.getElementById('actionsPanel');
    panel.style.display = 'block';

    // Initially disable all  build-dependent buttons
    document.getElementById('previewBtn').disabled = true;
    document.getElementById('downloadZipBtn').disabled = false;  // ZIP is always available
    document.getElementById('downloadApkBtn').disabled = true;   // Enable after APK build

    // Show project info
    const projectInfo = document.getElementById('projectInfo');
    projectInfo.innerHTML = `
        <h3>Project Information</h3>
        <p><strong>Name:</strong> ${data.project_name}</p>
        <p><strong>ID:</strong> #${data.id}</p>
        <p><strong>Files:</strong> ${data.files_count} generated</p>
        <p><strong>Status:</strong> ✅ Code Ready</p>
        <p><strong>Next:</strong> Click "Build APK" or download ZIP</p>
    `;
}

function hideActionsPanel() {
    document.getElementById('actionsPanel').style.display = 'none';
}
