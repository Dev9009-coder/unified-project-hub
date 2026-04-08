// Prompt2Flutter Enhanced — Tab-Aware Feature Selection UI

// ─── STATE ──────────────────────────────────────────────────
let currentAnalysis = null;
let selectedFeatures = {};   // { featureId: featureObj }
let currentGenerationId = null;
let isProcessing = false;

const TAB_COLORS = [
  { badge: 'tab-c0', dot: '#818cf8' },
  { badge: 'tab-c1', dot: '#34d399' },
  { badge: 'tab-c2', dot: '#fbbf24' },
  { badge: 'tab-c3', dot: '#f87171' },
  { badge: 'tab-c4', dot: '#22d3ee' },
];

const TAB_SVG_ICONS = [
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z"/></svg>',
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'
];

// ─── INIT ────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.chip').forEach(c =>
    c.addEventListener('click', () => {
      document.getElementById('userInput').value = c.dataset.p;
    })
  );
  document.getElementById('analyzeBtn').addEventListener('click', handleAnalyze);
  document.getElementById('backBtn').addEventListener('click', goBack);
  document.getElementById('confirmBtn').addEventListener('click', handleGenerate);
  document.getElementById('previewBtn').addEventListener('click', handlePreview);
  document.getElementById('downloadZipBtn').addEventListener('click', () => {
    if (currentGenerationId) window.location.href = 'api/download_zip/' + currentGenerationId;
  });
  document.getElementById('downloadApkBtn').addEventListener('click', handleDownloadApk);
});

// ─── STEP INDICATOR ──────────────────────────────────────────
function setStep(n) {
  [1, 2, 3].forEach(i => {
    const el = document.getElementById('step' + i);
    el.classList.remove('active', 'done');
    if (i < n) el.classList.add('done');
    else if (i === n) el.classList.add('active');
  });
  ['conn12', 'conn23'].forEach((id, idx) => {
    document.getElementById(id).classList.toggle('done', n > idx + 1);
  });
}

function goBack() {
  setStep(1);
  document.getElementById('inputPanel').style.display = 'block';
  document.getElementById('featuresPanel').style.display = 'none';
}

// ─── STEP 1: ANALYZE ─────────────────────────────────────────
async function handleAnalyze() {
  if (isProcessing) return;
  const input = document.getElementById('userInput').value.trim();
  if (!input) { alert('Please enter your app idea'); return; }

  const category = document.getElementById('category').value.trim() || 'General';
  isProcessing = true;
  setBtn('analyzeBtn', true, '&#129302; Analyzing...');
  try {
    const res = await fetch('api/analyze_idea', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_input: input, category })
    });
    const data = await res.json();
    if (data.status !== 'success') throw new Error(data.message);

    currentAnalysis = data;
    selectedFeatures = {};
    renderFeaturesPanel(data);

    setStep(2);
    document.getElementById('inputPanel').style.display = 'none';
    document.getElementById('featuresPanel').style.display = 'block';
  } catch (e) {
    alert('Analysis error: ' + e.message);
  } finally {
    isProcessing = false;
    setBtn('analyzeBtn', false, 'Analyze with AI');
  }
}

// ─── RENDER STEP 2 ───────────────────────────────────────────
function renderFeaturesPanel(data) {
  document.getElementById('appName').textContent = data.app_name || 'Your App';
  document.getElementById('appSummaryText').textContent = data.app_summary || '';
  document.getElementById('appEmoji').textContent = guessEmoji(data.app_name, data.app_summary);

  const allFeats = [
    ...(data.core_features || []),
    ...(data.advanced_features || []),
    ...(data.optional_features || []),
  ];
  const tabs = buildTabList(allFeats);
  document.getElementById('tabCountHint').textContent = tabs.length;

  const container = document.getElementById('featureGroupsContainer');
  container.innerHTML = '';

  const groups = [
    { key: 'core_features', label: 'Core Features', cls: 'fg-core', badge: 'Essential', autoSel: true },
    { key: 'advanced_features', label: 'Advanced Features', cls: 'fg-advanced', badge: 'Recommended', autoSel: false },
    { key: 'optional_features', label: 'Optional Features', cls: 'fg-optional', badge: 'Optional', autoSel: false },
  ];

  groups.forEach(g => {
    const feats = data[g.key] || [];
    if (!feats.length) return;

    const gEl = document.createElement('div');
    gEl.className = 'feature-group';
    gEl.innerHTML =
      '<div class="feature-group-header">' +
      '<span class="fg-label ' + g.cls + '">' + g.badge + '</span>' +
      '<strong style="font-size:0.9rem;color:var(--text)">' + g.label + '</strong>' +
      '<button class="fg-select-btn" onclick="selectAllGroup(\'' + g.key + '\',true)" style="margin-left:auto">Select All</button>' +
      '<button class="fg-select-btn" style="color:var(--text2);margin-left:0.6rem" onclick="selectAllGroup(\'' + g.key + '\',false)">Clear</button>' +
      '</div>' +
      '<div id="fg_' + g.key + '"></div>';
    container.appendChild(gEl);

    feats.forEach((feat, idx) => {
      const fid = g.key + '_' + idx;
      const tabIdx = feat.tab_index !== undefined ? feat.tab_index % tabs.length : idx % tabs.length;
      const tabName = feat.tab_name || tabs[tabIdx] || ('Tab ' + (tabIdx + 1));
      const tcol = TAB_COLORS[tabIdx % TAB_COLORS.length];
      const isSel = g.autoSel;

      if (isSel) {
        selectedFeatures[fid] = { ...feat, fid, groupKey: g.key, tabIndex: tabIdx, tabName };
      }

      const selCls = isSel ? (g.key === 'advanced_features' ? 'sel-advanced' : 'sel-core') : '';
      const card = document.createElement('div');
      card.className = 'feature-card ' + selCls;
      card.id = 'card_' + fid;
      card.innerHTML =
        '<div class="fc-top">' +
        '<div class="fc-checkbox">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"/></svg>' +
        '</div>' +
        '<span class="fc-title">' + escH(feat.title) + '</span>' +
        '<span class="fc-tab-badge ' + tcol.badge + '">' + escH(tabName) + '</span>' +
        '</div>' +
        '<div class="fc-body">' +
        '<div class="fc-user"><strong>User:</strong> ' + escH(feat.user_perspective) + '</div>' +
        '<div class="fc-tech"><strong>Tech:</strong> ' + escH(feat.technical_perspective) + '</div>' +
        '</div>';

      card.addEventListener('click', () => doToggle(fid, feat, g.key, tabIdx, tabName));
      document.getElementById('fg_' + g.key).appendChild(card);
    });
  });

  updateSidebar(tabs);
}

// ─── TABS ────────────────────────────────────────────────────
function buildTabList(features) {
  const seen = [], seenSet = new Set();
  features.forEach(f => {
    const tn = f.tab_name || f.tab || null;
    if (tn && !seenSet.has(tn)) { seen.push(tn); seenSet.add(tn); }
  });
  if (!seen.length) return ['Home', 'Dashboard', 'History', 'Analytics', 'Profile'].slice(0, 5);
  return seen.slice(0, 5);
}

// ─── TOGGLE ──────────────────────────────────────────────────
function doToggle(fid, feat, groupKey, tabIdx, tabName) {
  if (selectedFeatures[fid]) {
    delete selectedFeatures[fid];
    const card = document.getElementById('card_' + fid);
    if (card) card.className = 'feature-card';
  } else {
    selectedFeatures[fid] = { ...feat, fid, groupKey, tabIndex: tabIdx, tabName };
    const card = document.getElementById('card_' + fid);
    const cls = groupKey === 'advanced_features' ? 'sel-advanced' : 'sel-core';
    if (card) card.className = 'feature-card ' + cls;
  }
  updateSidebar(buildTabList(Object.values(selectedFeatures)));
}

function selectAllGroup(groupKey, val) {
  const feats = (currentAnalysis && currentAnalysis[groupKey]) ? currentAnalysis[groupKey] : [];
  const allF = [
    ...(currentAnalysis.core_features || []),
    ...(currentAnalysis.advanced_features || []),
    ...(currentAnalysis.optional_features || []),
  ];
  const tabs = buildTabList(allF);
  feats.forEach((feat, idx) => {
    const fid = groupKey + '_' + idx;
    const tabIdx = feat.tab_index !== undefined ? feat.tab_index % tabs.length : idx % tabs.length;
    const tabName = feat.tab_name || tabs[tabIdx] || ('Tab ' + (tabIdx + 1));
    const card = document.getElementById('card_' + fid);
    if (val) {
      selectedFeatures[fid] = { ...feat, fid, groupKey, tabIndex: tabIdx, tabName };
      const cls = groupKey === 'advanced_features' ? 'sel-advanced' : 'sel-core';
      if (card) card.className = 'feature-card ' + cls;
    } else {
      delete selectedFeatures[fid];
      if (card) card.className = 'feature-card';
    }
  });
  updateSidebar(tabs);
}

// ─── SIDEBAR ─────────────────────────────────────────────────
function updateSidebar(tabs) {
  const all = Object.values(selectedFeatures);
  const core = all.filter(f => f.groupKey === 'core_features').length;
  const adv = all.filter(f => f.groupKey === 'advanced_features').length;
  const opt = all.filter(f => f.groupKey === 'optional_features').length;

  document.getElementById('summaryCount').textContent = all.length;
  document.getElementById('pillCore').textContent = 'Core: ' + core;
  document.getElementById('pillAdv').textContent = 'Advanced: ' + adv;
  document.getElementById('pillOpt').textContent = 'Optional: ' + opt;

  // Phone mockup tabs
  const phoneTabs = document.getElementById('phoneTabs');
  phoneTabs.innerHTML = '';
  tabs.slice(0, 5).forEach((t, i) => {
    const el = document.createElement('div');
    el.className = 'ph-tab' + (i === 0 ? ' active' : '');
    el.innerHTML = (TAB_SVG_ICONS[i] || TAB_SVG_ICONS[0]) +
      '<span style="font-size:0.42rem">' + t + '</span>' +
      '<div class="ph-tab-dot"></div>';
    phoneTabs.appendChild(el);
  });

  // Sidebar tab list
  const tabsList = document.getElementById('summaryTabsList');
  tabsList.innerHTML = '';
  tabs.slice(0, 5).forEach((t, i) => {
    const cnt = all.filter(f => f.tabIndex === i).length;
    const el = document.createElement('div');
    el.className = 'stab-item';
    el.innerHTML =
      '<span class="stab-dot" style="background:' + TAB_COLORS[i % TAB_COLORS.length].dot + '"></span>' +
      '<span style="flex:1">' + escH(t) + '</span>' +
      '<span style="font-size:0.72rem;color:var(--text2)">' + cnt + ' feature' + (cnt !== 1 ? 's' : '') + '</span>';
    tabsList.appendChild(el);
  });

  document.getElementById('confirmBtn').disabled = core === 0;
}

// ─── STEP 3: GENERATE ────────────────────────────────────────
async function handleGenerate() {
  const all = Object.values(selectedFeatures);
  if (!all.length || isProcessing) return;
  isProcessing = true;

  setStep(3);
  document.getElementById('featuresPanel').style.display = 'none';
  document.getElementById('generationPanel').style.display = 'block';
  clearLogs();
  setBtn('confirmBtn', true, 'Generating...');

  try {
    log('[1/3] Optimizing prompt with AI', 'info');
    const optRes = await fetch('api/optimize_prompt', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        app_name: currentAnalysis.app_name,
        app_summary: currentAnalysis.app_summary,
        selected_features: all
      })
    });
    const optData = await optRes.json();
    if (optData.status !== 'success') throw new Error(optData.message);
    log('Prompt optimized (' + optData.optimized_prompt.length + ' chars)', 'success');

    log('[2/3] Generating Flutter code (AI)...', 'info');
    const genRes = await fetch('api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        prompt: optData.optimized_prompt,
        category: document.getElementById('category').value || 'General'
      })
    });
    const genData = await genRes.json();

    if (genData.status === 'started') {
      log('Generation started in background (ID: ' + genData.id + ')', 'info');
      pollGeneration(genData.id);
    } else {
      throw new Error(genData.message || 'Failed to start generation');
    }

  } catch (e) {
    log('Error: ' + e.message, 'error');
    alert('Failed: ' + e.message);
  } finally {
    isProcessing = false;
    setBtn('confirmBtn', false, 'Generate App');
  }
}

// ─── POLLING ─────────────────────────────────────────────────
function pollGeneration(id) {
  const timer = setInterval(async () => {
    try {
      const res = await fetch('api/generate_progress/' + id);
      const data = await res.json();

      if (data.status) {
        log(data.status, data.completed ? (data.success ? 'success' : 'error') : 'info');
      }

      if (data.completed) {
        clearInterval(timer);
        isProcessing = false;
        setBtn('confirmBtn', false, 'Generate App');

        if (data.success) {
          currentGenerationId = data.id;
          log('Code generated! Project: ' + data.project_name + ' | Files: ' + data.files_count, 'success');
          document.getElementById('downloadZipBtn').disabled = false;
          document.getElementById('downloadApkBtn').disabled = false;
          document.getElementById('actionsPanel').style.display = 'grid';
          log('Click Download APK to start the build process.', 'info');
        } else {
          log('Generation failed: ' + (data.error || 'Unknown error'), 'error');
          alert('Generation failed. Check logs.');
        }
      }
    } catch (e) {
      log('Polling error: ' + e.message, 'error');
    }
  }, 3000);
}

// ─── WEB PREVIEW ─────────────────────────────────────────────
async function handlePreview() {
  if (!currentGenerationId) return;
  log('Building web preview...', 'info');
  setBtn('previewBtn', true, 'Building...');
  try {
    const res = await fetch('api/build_web/' + currentGenerationId, { method: 'POST' });
    const data = await res.json();
    if (data.status === 'success') {
      log('Web preview ready!', 'success');
      window.open('preview/' + currentGenerationId + '/', '_blank');
    } else {
      log('Web build failed: ' + (data.message || 'Unknown error'), 'error');
    }
  } catch (e) {
    log('Preview error: ' + e.message, 'error');
  } finally {
    setBtn('previewBtn', false, '🔍 Preview UI');
  }
}

// ─── APK BUILD ───────────────────────────────────────────────
async function handleDownloadApk() {
  if (!currentGenerationId) return;
  log('Initiating APK build process...', 'info');
  setBtn('downloadApkBtn', true, 'Building...');
  document.getElementById('buildProgressWrap').style.display = 'block';
  try {
    const res = await fetch('api/build_apk/' + currentGenerationId, { method: 'POST' });
    const data = await res.json();
    if (data.status === 'started' || data.status === 'processing' || data.status === 'success') {
      pollBuild(currentGenerationId);
    } else {
      log('Build failed: ' + data.message, 'error');
      setBtn('downloadApkBtn', false, 'Download APK');
    }
  } catch (e) {
    log('Request error: ' + e.message, 'error');
    setBtn('downloadApkBtn', false, 'Download APK');
  }
}

let pollTimer = null;
function pollBuild(id) {
  if (pollTimer) clearInterval(pollTimer);
  pollTimer = setInterval(async () => {
    try {
      const res = await fetch('api/build_progress/' + id);
      const data = await res.json();
      const pct = data.percentage || 0;
      document.getElementById('buildProgressBar').style.width = pct + '%';
      document.getElementById('buildPct').textContent = pct + '%';
      document.getElementById('buildStatusLabel').textContent = data.status || 'Building...';
      if (!data.completed) {
        setBtn('downloadApkBtn', true, 'Building... ' + pct + '%');
      } else {
        clearInterval(pollTimer);
        if (data.success) {
          log('APK build complete!', 'success');
          setBtn('downloadApkBtn', false, 'Download APK');
          document.getElementById('previewBtn').disabled = false;
          window.location.href = 'api/download_apk/' + id;
        } else {
          log('APK build failed: ' + data.error, 'error');
          setBtn('downloadApkBtn', false, 'Retry APK Build');
        }
      }
    } catch (e) { }
  }, 2000);
}

// ─── UTILS ───────────────────────────────────────────────────
function log(msg, type) {
  type = type || 'info';
  const box = document.getElementById('buildLogs');
  const pulse = box.querySelector('.pulse');
  if (pulse) pulse.remove();
  const el = document.createElement('div');
  el.className = 'log-entry log-' + type;
  const t = new Date().toLocaleTimeString();
  el.innerHTML = '<span class="log-time">[' + t + ']</span><span class="log-message"> ' + msg + '</span>';
  box.appendChild(el);
  box.scrollTop = box.scrollHeight;
}

function clearLogs() { document.getElementById('buildLogs').innerHTML = ''; }

function setBtn(id, disabled, html) {
  const el = document.getElementById(id);
  if (!el) return;
  el.disabled = disabled;
  el.innerHTML = html;
}

function escH(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function guessEmoji(name, summary) {
  const s = ((name || '') + ' ' + (summary || '')).toLowerCase();
  if (s.match(/fit|workout|exercise|gym/)) return '\uD83D\uDCAA';
  if (s.match(/finance|money|expense|budget/)) return '\uD83D\uDCB0';
  if (s.match(/health|medical|doctor|diet/)) return '\uD83C\uDFE5';
  if (s.match(/recipe|food|cook|meal/)) return '\uD83C\uDF73';
  if (s.match(/study|note|student|school/)) return '\uD83D\uDCDA';
  if (s.match(/work|task|project|log/)) return '\uD83D\uDDC2';
  if (s.match(/habit|streak|track/)) return '\u2705';
  if (s.match(/travel|trip|tour/)) return '\u2708\uFE0F';
  return '\uD83D\uDCF1';
}

window.selectAllGroup = selectAllGroup;
