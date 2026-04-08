"""Helper script to write the new HTML template and JS for the feature selection UI."""
import os
BASE = os.path.dirname(os.path.abspath(__file__))

# ── HTML ──────────────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Prompt2Flutter — AI App Builder</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='prompt2flutter.css') }}">
    <style>
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
        :root {
            --primary: #6366f1; --secondary: #8b5cf6; --accent: #06b6d4;
            --success: #10b981; --warning: #f59e0b; --danger: #ef4444;
            --bg: #0f0f1a; --bg2: #16162a; --bg3: #1e1e38;
            --border: rgba(99,102,241,0.18); --text: #e2e8f0; --text2: #94a3b8;
            --glow: 0 0 20px rgba(99,102,241,0.35); --radius: 16px;
        }
        body { font-family: 'Segoe UI',system-ui,sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; overflow-x: hidden; }
        body::before { content: ''; position: fixed; inset: 0; background: radial-gradient(ellipse 80vw 60vh at 20% 10%, rgba(99,102,241,0.12) 0%, transparent 60%), radial-gradient(ellipse 60vw 50vh at 80% 80%, rgba(139,92,246,0.10) 0%, transparent 60%); pointer-events: none; z-index: 0; }
        .container { max-width: 1100px; margin: 0 auto; padding: 0 1.25rem 3rem; position: relative; z-index: 1; }
        /* HEADER */
        .app-header { display: flex; align-items: center; justify-content: space-between; padding: 1.5rem 0 1rem; border-bottom: 1px solid var(--border); margin-bottom: 2rem; }
        .logo-section { display: flex; align-items: center; gap: 1rem; }
        .logo-icon { width: 44px; height: 44px; background: linear-gradient(135deg,var(--primary),var(--secondary)); border-radius: 12px; display: flex; align-items: center; justify-content: center; box-shadow: var(--glow); flex-shrink: 0; }
        .logo-icon svg { width: 24px; height: 24px; stroke: white; }
        .app-header h1 { font-size: 1.5rem; font-weight: 800; background: linear-gradient(135deg,var(--primary),var(--accent)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
        .tagline { font-size: 0.8rem; color: var(--text2); margin-top: 2px; }
        .badge-ai { background: linear-gradient(135deg,var(--primary),var(--secondary)); color: white; padding: 0.3rem 0.9rem; border-radius: 99px; font-size: 0.75rem; font-weight: 700; box-shadow: var(--glow); }
        /* STEPS */
        .step-indicator { display: flex; align-items: center; justify-content: center; margin-bottom: 2.5rem; }
        .step-item { display: flex; align-items: center; gap: 0.6rem; padding: 0.6rem 1.4rem; border-radius: 99px; background: var(--bg3); border: 1.5px solid var(--border); color: var(--text2); font-size: 0.85rem; font-weight: 600; transition: all 0.3s; white-space: nowrap; }
        .step-item.active { background: linear-gradient(135deg,var(--primary),var(--secondary)); border-color: transparent; color: white; box-shadow: var(--glow); }
        .step-item.done { background: rgba(16,185,129,0.15); border-color: var(--success); color: var(--success); }
        .step-connector { width: 48px; height: 2px; background: var(--border); transition: background 0.3s; flex-shrink: 0; }
        .step-connector.done { background: var(--success); }
        .step-num { width: 24px; height: 24px; border-radius: 50%; background: rgba(255,255,255,0.15); display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 800; flex-shrink: 0; }
        /* PANEL */
        .panel { background: var(--bg2); border: 1px solid var(--border); border-radius: var(--radius); padding: 2rem; margin-bottom: 1.5rem; box-shadow: 0 4px 40px rgba(0,0,0,0.3); }
        .panel-title { display: flex; align-items: center; gap: 0.75rem; font-size: 1.2rem; font-weight: 700; color: var(--text); margin-bottom: 1.5rem; flex-wrap: wrap; }
        .panel-title svg { width: 22px; height: 22px; stroke: var(--primary); flex-shrink: 0; }
        .panel-title .pt-sub { font-size: 0.8rem; color: var(--text2); font-weight: 400; margin-left: auto; }
        /* FORM */
        label { display: block; font-size: 0.82rem; font-weight: 700; color: var(--text2); margin-bottom: 0.4rem; text-transform: uppercase; letter-spacing: 0.06em; }
        textarea, input[type="text"] { width: 100%; background: var(--bg3); border: 1.5px solid var(--border); border-radius: 10px; color: var(--text); padding: 0.85rem 1rem; font-size: 0.95rem; font-family: inherit; transition: border-color 0.2s, box-shadow 0.2s; resize: vertical; }
        textarea:focus, input[type="text"]:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px rgba(99,102,241,0.18); }
        textarea { min-height: 155px; line-height: 1.6; margin-bottom: 1.25rem; }
        input[type="text"] { margin-bottom: 1.25rem; }
        /* BUTTONS */
        .btn { display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.75rem 1.5rem; border-radius: 10px; border: none; cursor: pointer; font-size: 0.9rem; font-weight: 700; transition: all 0.2s; justify-content: center; font-family: inherit; }
        .btn:disabled { opacity: 0.45; cursor: not-allowed; }
        .btn svg { width: 18px; height: 18px; flex-shrink: 0; }
        .btn-primary { background: linear-gradient(135deg,var(--primary),var(--secondary)); color: white; box-shadow: var(--glow); }
        .btn-primary:not(:disabled):hover { transform: translateY(-2px); box-shadow: 0 6px 28px rgba(99,102,241,0.5); }
        .btn-secondary { background: var(--bg3); color: var(--text); border: 1.5px solid var(--border); }
        .btn-secondary:not(:disabled):hover { border-color: var(--primary); color: var(--primary); }
        .btn-lg { padding: 0.9rem 2rem; font-size: 1rem; border-radius: 12px; }
        /* CHIPS */
        .chips-grid { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1.25rem; }
        .chip { padding: 0.4rem 1rem; border-radius: 99px; background: var(--bg3); border: 1.5px solid var(--border); color: var(--text2); font-size: 0.8rem; cursor: pointer; transition: all 0.2s; user-select: none; }
        .chip:hover { border-color: var(--primary); color: var(--primary); background: rgba(99,102,241,0.08); }
        /* APP BANNER */
        .app-banner { background: linear-gradient(135deg,rgba(99,102,241,0.2),rgba(139,92,246,0.15)); border: 1px solid rgba(99,102,241,0.3); border-radius: 12px; padding: 1.25rem 1.5rem; margin-bottom: 1.75rem; display: flex; align-items: center; gap: 1.2rem; }
        .app-banner-icon { width: 52px; height: 52px; background: linear-gradient(135deg,var(--primary),var(--secondary)); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; flex-shrink: 0; box-shadow: var(--glow); }
        .app-banner-info h3 { font-size: 1.15rem; font-weight: 800; margin-bottom: 0.25rem; }
        .app-banner-info p { font-size: 0.88rem; color: var(--text2); line-height: 1.5; }
        /* TAB HINT */
        .tab-hint { background: rgba(6,182,212,0.08); border: 1px solid rgba(6,182,212,0.25); border-radius: 10px; padding: 0.9rem 1.25rem; margin-bottom: 1.5rem; display: flex; align-items: center; gap: 0.75rem; font-size: 0.85rem; color: #67e8f9; }
        .tab-hint svg { width: 18px; height: 18px; stroke: #22d3ee; flex-shrink: 0; }
        .tab-hint strong { color: var(--text); }
        /* FEATURES LAYOUT */
        .features-layout { display: grid; grid-template-columns: 1fr 270px; gap: 1.5rem; align-items: start; }
        @media (max-width: 768px) { .features-layout { grid-template-columns: 1fr; } }
        /* FEATURE GROUP */
        .feature-group { margin-bottom: 1.75rem; }
        .feature-group-header { display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.85rem; flex-wrap: wrap; }
        .fg-label { font-size: 0.7rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.1em; padding: 0.25rem 0.7rem; border-radius: 99px; flex-shrink: 0; }
        .fg-core     { background: rgba(99,102,241,0.15); color: #818cf8; }
        .fg-advanced { background: rgba(245,158,11,0.15);  color: #fbbf24; }
        .fg-optional { background: rgba(148,163,184,0.12); color: var(--text2); }
        .fg-select-btn { font-size: 0.78rem; color: var(--primary); cursor: pointer; background: none; border: none; font-weight: 600; font-family: inherit; padding: 0; }
        .fg-select-btn:hover { opacity: 0.75; }
        /* FEATURE CARD */
        .feature-card { background: var(--bg3); border: 1.5px solid var(--border); border-radius: 12px; padding: 1rem 1.1rem; margin-bottom: 0.55rem; cursor: pointer; transition: all 0.2s; }
        .feature-card:hover { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(99,102,241,0.1); transform: translateX(3px); }
        .feature-card.sel-core     { border-color: var(--primary); background: rgba(99,102,241,0.08); }
        .feature-card.sel-advanced { border-color: var(--warning);  background: rgba(245,158,11,0.06); }
        .fc-top { display: flex; align-items: center; gap: 0.7rem; }
        .fc-checkbox { width: 20px; height: 20px; border-radius: 6px; border: 2px solid var(--border); background: var(--bg2); display: flex; align-items: center; justify-content: center; flex-shrink: 0; transition: all 0.2s; }
        .feature-card.sel-core     .fc-checkbox { background: var(--primary); border-color: var(--primary); }
        .feature-card.sel-advanced .fc-checkbox { background: var(--warning);  border-color: var(--warning); }
        .fc-checkbox svg { width: 12px; height: 12px; stroke: white; display: none; }
        .feature-card.sel-core     .fc-checkbox svg,
        .feature-card.sel-advanced .fc-checkbox svg { display: block; }
        .fc-title { font-size: 0.92rem; font-weight: 700; color: var(--text); flex: 1; }
        .fc-tab-badge { font-size: 0.68rem; font-weight: 700; padding: 0.2rem 0.6rem; border-radius: 99px; white-space: nowrap; flex-shrink: 0; }
        .tab-c0 { background: rgba(99,102,241,0.18); color: #818cf8; }
        .tab-c1 { background: rgba(16,185,129,0.18);  color: #34d399; }
        .tab-c2 { background: rgba(245,158,11,0.18);  color: #fbbf24; }
        .tab-c3 { background: rgba(239,68,68,0.18);   color: #f87171; }
        .tab-c4 { background: rgba(6,182,212,0.18);   color: #22d3ee; }
        .fc-body { margin-top: 0.55rem; margin-left: 2rem; }
        .fc-user { font-size: 0.82rem; color: var(--text2); line-height: 1.5; margin-bottom: 0.4rem; }
        .fc-tech { font-size: 0.78rem; color: var(--text2); background: rgba(0,0,0,0.2); border-left: 3px solid var(--primary); border-radius: 0 6px 6px 0; padding: 0.35rem 0.6rem; line-height: 1.5; }
        /* SIDEBAR */
        .sidebar-summary { position: sticky; top: 1rem; }
        .summary-card { background: var(--bg3); border: 1.5px solid var(--border); border-radius: var(--radius); overflow: hidden; }
        .summary-header { background: linear-gradient(135deg,var(--primary),var(--secondary)); padding: 1rem 1.25rem; font-weight: 800; font-size: 0.95rem; color: white; }
        .summary-body { padding: 1rem 1.25rem; }
        .summary-count-row { display: flex; align-items: baseline; gap: 0.4rem; margin-bottom: 0.75rem; }
        .summary-count-num { font-size: 2.8rem; font-weight: 900; background: linear-gradient(135deg,var(--primary),var(--accent)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; line-height: 1; }
        .summary-count-label { font-size: 0.82rem; color: var(--text2); }
        .summary-pills { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 1rem; }
        .sum-pill { font-size: 0.73rem; font-weight: 700; padding: 0.25rem 0.65rem; border-radius: 99px; background: var(--bg2); border: 1px solid var(--border); color: var(--text2); }
        .summary-divider { height: 1px; background: var(--border); margin: 0.75rem 0; }
        /* PHONE MOCKUP */
        .phone-wrap { width: 100%; max-width: 200px; margin: 0 auto 1rem; }
        .phone-frame { background: #0a0a18; border: 2px solid rgba(99,102,241,0.4); border-radius: 22px; padding: 8px; box-shadow: 0 8px 32px rgba(0,0,0,0.5); }
        .phone-screen { background: var(--bg2); border-radius: 15px; overflow: hidden; }
        .phone-sb { background: var(--bg3); height: 18px; display: flex; align-items: center; padding: 0 8px; font-size: 0.5rem; color: var(--text2); justify-content: space-between; }
        .phone-content { padding: 6px 5px 0; }
        .ph-bar { background: var(--bg3); border-radius: 5px; height: 7px; margin-bottom: 4px; }
        .ph-bar.short { width: 55%; }
        .ph-card { height: 38px; background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.2); border-radius: 7px; margin-bottom: 4px; }
        .phone-tabbar { background: var(--bg3); border-top: 1px solid var(--border); display: flex; justify-content: space-around; padding: 5px 0; margin-top: 5px; }
        .ph-tab { display: flex; flex-direction: column; align-items: center; gap: 2px; flex: 1; padding: 2px; font-size: 0.42rem; color: var(--text2); }
        .ph-tab.active { color: var(--primary); }
        .ph-tab svg { width: 11px; height: 11px; flex-shrink: 0; }
        .ph-tab-dot { width: 4px; height: 4px; border-radius: 50%; background: currentColor; opacity: 0; }
        .ph-tab.active .ph-tab-dot { opacity: 1; }
        /* STAB */
        .stab-item { display: flex; align-items: center; gap: 0.5rem; padding: 0.4rem 0; border-bottom: 1px solid var(--border); font-size: 0.8rem; }
        .stab-item:last-child { border-bottom: none; }
        .stab-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
        /* BUILD LOGS */
        .build-logs { background: #08080f; border: 1px solid var(--border); border-radius: 10px; padding: 1rem; max-height: 300px; overflow-y: auto; font-family: 'Courier New',monospace; font-size: 0.82rem; margin: 1rem 0; }
        .log-entry { padding: 0.2rem 0; line-height: 1.5; display: flex; gap: 0.75rem; }
        .log-time { color: var(--text2); flex-shrink: 0; }
        .log-info { color: #94a3b8; } .log-success { color: var(--success); } .log-warning { color: var(--warning); } .log-error { color: var(--danger); }
        /* PROGRESS */
        .build-progress-wrap { display: none; margin: 1rem 0; background: var(--bg3); border-radius: 10px; padding: 1rem 1.25rem; border: 1px solid var(--border); }
        .progress-info { display: flex; justify-content: space-between; margin-bottom: 0.6rem; font-size: 0.85rem; font-weight: 600; }
        .progress-track { width: 100%; height: 10px; background: var(--bg2); border-radius: 5px; overflow: hidden; }
        .progress-bar { height: 100%; background: linear-gradient(90deg,var(--primary),var(--accent)); border-radius: 5px; width: 0%; transition: width 0.4s ease; }
        /* ACTION CARDS */
        .actions-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 1rem; margin-top: 1.5rem; }
        @media (max-width: 600px) { .actions-grid { grid-template-columns: 1fr; } }
        .action-card { background: var(--bg3); border: 1.5px solid var(--border); border-radius: 14px; padding: 1.25rem; text-align: center; cursor: pointer; transition: all 0.25s; display: flex; flex-direction: column; align-items: center; gap: 0.6rem; font-family: inherit; color: var(--text); width: 100%; }
        .action-card:not(:disabled):hover { border-color: var(--primary); transform: translateY(-3px); box-shadow: var(--glow); }
        .action-card:disabled { opacity: 0.4; cursor: not-allowed; }
        .action-icon { width: 46px; height: 46px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.4rem; }
        .ai-purple { background: rgba(99,102,241,0.15); } .ai-green { background: rgba(16,185,129,0.15); } .ai-blue { background: rgba(6,182,212,0.15); }
        .action-label { font-size: 0.85rem; font-weight: 700; } .action-sub { font-size: 0.72rem; color: var(--text2); }
        /* FOOTER */
        .app-footer { text-align: center; padding: 2rem 0 1rem; border-top: 1px solid var(--border); margin-top: 2rem; color: var(--text2); font-size: 0.82rem; }
        /* ANIMATIONS */
        @keyframes fadeSlide { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: translateY(0); } }
        .animate-in { animation: fadeSlide 0.4s ease forwards; }
        @keyframes pulse-dot { 0%,100% { opacity: 1; } 50% { opacity: 0.4; } }
        .pulse { animation: pulse-dot 1.2s ease-in-out infinite; }
    </style>
</head>
<body>
<div class="container">

    <!-- HEADER -->
    <header class="app-header">
        <div class="logo-section">
            <div class="logo-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke-width="2">
                    <polygon points="12 2 2 7 12 12 22 7 12 2"></polygon>
                    <polyline points="2 17 12 22 22 17"></polyline>
                    <polyline points="2 12 12 17 22 12"></polyline>
                </svg>
            </div>
            <div>
                <h1>Prompt2Flutter</h1>
                <p class="tagline">AI &middot; Feature Selection &middot; APK Builder</p>
            </div>
        </div>
        <span class="badge-ai">&#10022; AI Powered</span>
    </header>

    <!-- STEP INDICATOR -->
    <div class="step-indicator">
        <div class="step-item active" id="step1"><span class="step-num" id="sn1">1</span>&nbsp;Describe</div>
        <div class="step-connector" id="conn12"></div>
        <div class="step-item" id="step2"><span class="step-num" id="sn2">2</span>&nbsp;Select Features</div>
        <div class="step-connector" id="conn23"></div>
        <div class="step-item" id="step3"><span class="step-num" id="sn3">3</span>&nbsp;Build APK</div>
    </div>

    <!-- ═══ STEP 1: DESCRIBE ═══ -->
    <div id="inputPanel" class="panel animate-in">
        <div class="panel-title">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="2">
                <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/>
                <path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/>
            </svg>
            Step 1 &mdash; Describe Your App Idea
            <span class="pt-sub">AI will plan 4-5 navigation tabs automatically</span>
        </div>

        <label>App Category</label>
        <input type="text" id="category" placeholder="e.g. Fitness, Finance, Health, Productivity&hellip;">

        <label>Quick Prompts</label>
        <div class="chips-grid">
            <div class="chip" data-p="A fitness tracker with workout logs, step counter, calorie tracking and progress charts">&#128170; Fitness Tracker</div>
            <div class="chip" data-p="A personal finance manager with expense tracking, budget goals, income logs and monthly reports">&#128176; Finance Manager</div>
            <div class="chip" data-p="A daily habit tracker with streak counter, reminders, progress charts and history calendar">&#9989; Habit Tracker</div>
            <div class="chip" data-p="A student notes app with subject-wise notes, to-do tasks, schedule planner and grade tracker">&#128218; Student Planner</div>
            <div class="chip" data-p="A recipe app with meal planner, ingredient tracker, grocery list and cooking timer">&#127859; Recipe Planner</div>
            <div class="chip" data-p="A work log app with daily task entry, project tracking, time logging and weekly summary">&#128193; Work Log</div>
        </div>

        <label>Your App Idea</label>
        <textarea id="userInput" placeholder="Describe your app. Gemini will break it into 4-5 clean navigation tabs, each with simple features — perfect for APK builds.

Example: A fitness tracker with workout logs, meal logging, progress charts, reminders and user profile."></textarea>

        <button id="analyzeBtn" class="btn btn-primary btn-lg" style="width:100%">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
            Analyze with Gemini AI
        </button>
    </div>

    <!-- ═══ STEP 2: SELECT FEATURES ═══ -->
    <div id="featuresPanel" style="display:none">

        <div class="app-banner animate-in">
            <div class="app-banner-icon" id="appEmoji">&#128242;</div>
            <div class="app-banner-info">
                <h3 id="appName">App Name</h3>
                <p id="appSummaryText">Summary appears here.</p>
            </div>
        </div>

        <div class="tab-hint animate-in">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="2">
                <rect x="2" y="3" width="20" height="14" rx="2"/>
                <path d="M8 21h8M12 17v4"/>
            </svg>
            <div>
                <strong>Auto Tab Layout:</strong> Selected features will be grouped into
                <strong id="tabCountHint">4&ndash;5</strong> bottom navigation tabs &mdash;
                simple, clean, APK-build friendly.
            </div>
        </div>

        <div class="features-layout">

            <!-- Feature groups -->
            <div id="featureGroupsContainer"></div>

            <!-- Sidebar summary -->
            <div class="sidebar-summary">
                <div class="summary-card">
                    <div class="summary-header">&#128203; Selection Summary</div>
                    <div class="summary-body">
                        <div class="summary-count-row">
                            <div class="summary-count-num" id="summaryCount">0</div>
                            <div class="summary-count-label">features<br>selected</div>
                        </div>
                        <div class="summary-pills">
                            <span class="sum-pill" id="pillCore">Core: 0</span>
                            <span class="sum-pill" id="pillAdv">Advanced: 0</span>
                            <span class="sum-pill" id="pillOpt">Optional: 0</span>
                        </div>
                        <div class="summary-divider"></div>

                        <!-- Phone mockup -->
                        <div class="phone-wrap">
                            <div class="phone-frame">
                                <div class="phone-screen">
                                    <div class="phone-sb"><span>9:41</span><span>&#128246;</span></div>
                                    <div class="phone-content">
                                        <div class="ph-bar"></div>
                                        <div class="ph-bar short"></div>
                                        <div class="ph-card"></div>
                                        <div class="ph-card" style="opacity:0.5"></div>
                                    </div>
                                    <div class="phone-tabbar" id="phoneTabs"></div>
                                </div>
                            </div>
                        </div>

                        <div id="summaryTabsList"></div>
                        <div class="summary-divider"></div>

                        <button id="confirmBtn" class="btn btn-primary" style="width:100%" disabled>
                            <svg viewBox="0 0 24 24" fill="none" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
                            Generate App
                        </button>
                        <button id="backBtn" class="btn btn-secondary" style="width:100%;margin-top:0.6rem">
                            <svg viewBox="0 0 24 24" fill="none" stroke-width="2"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
                            Back
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- ═══ STEP 3: GENERATE & BUILD ═══ -->
    <div id="generationPanel" style="display:none">
        <div class="panel animate-in">
            <div class="panel-title">
                <svg viewBox="0 0 24 24" fill="none" stroke-width="2">
                    <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
                </svg>
                Step 3 &mdash; Generating &amp; Building Your Flutter App
            </div>

            <div class="build-progress-wrap" id="buildProgressWrap">
                <div class="progress-info">
                    <span id="buildStatusLabel">&#9881; Preparing&hellip;</span>
                    <span id="buildPct">0%</span>
                </div>
                <div class="progress-track">
                    <div class="progress-bar" id="buildProgressBar"></div>
                </div>
            </div>

            <div class="build-logs" id="buildLogs">
                <div class="log-entry log-info pulse">
                    <span class="log-time">--:--:--</span>
                    <span class="log-message">Waiting to start&hellip;</span>
                </div>
            </div>

            <div class="actions-grid" id="actionsPanel" style="display:none">
                <button class="action-card" id="previewBtn" disabled>
                    <div class="action-icon ai-blue">&#128269;</div>
                    <div class="action-label">Preview UI</div>
                    <div class="action-sub">Open web preview</div>
                </button>
                <button class="action-card" id="downloadZipBtn" disabled>
                    <div class="action-icon ai-purple">&#128230;</div>
                    <div class="action-label">Download ZIP</div>
                    <div class="action-sub">Flutter source code</div>
                </button>
                <button class="action-card" id="downloadApkBtn" disabled>
                    <div class="action-icon ai-green">&#128241;</div>
                    <div class="action-label">Download APK</div>
                    <div class="action-sub">Android install file</div>
                </button>
            </div>
        </div>
    </div>

    <footer class="app-footer">
        Built with &#10084;&#65039; using <strong>Gemini AI</strong> + <strong>Flutter</strong>
    </footer>
</div>
<script src="{{ url_for('static', filename='prompt2flutter_enhanced.js') }}"></script>
</body>
</html>
"""

# ── JS ───────────────────────────────────────────────────────────────────────
JS = r"""// Prompt2Flutter Enhanced — Tab-Aware Feature Selection UI

// ─── STATE ──────────────────────────────────────────────────
let currentAnalysis    = null;
let selectedFeatures   = {};   // { featureId: featureObj }
let currentGenerationId = null;
let isProcessing       = false;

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
  document.getElementById('previewBtn').addEventListener('click', () => {
    if (currentGenerationId) window.open('/preview/' + currentGenerationId + '/', '_blank');
  });
  document.getElementById('downloadZipBtn').addEventListener('click', () => {
    if (currentGenerationId) window.location.href = '/api/download_zip/' + currentGenerationId;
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
  document.getElementById('inputPanel').style.display    = 'block';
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
    const res  = await fetch('/api/analyze_idea', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_input: input, category })
    });
    const data = await res.json();
    if (data.status !== 'success') throw new Error(data.message);

    currentAnalysis  = data;
    selectedFeatures = {};
    renderFeaturesPanel(data);

    setStep(2);
    document.getElementById('inputPanel').style.display    = 'none';
    document.getElementById('featuresPanel').style.display = 'block';
  } catch (e) {
    alert('Analysis error: ' + e.message);
  } finally {
    isProcessing = false;
    setBtn('analyzeBtn', false, 'Analyze with Gemini AI');
  }
}

// ─── RENDER STEP 2 ───────────────────────────────────────────
function renderFeaturesPanel(data) {
  document.getElementById('appName').textContent        = data.app_name    || 'Your App';
  document.getElementById('appSummaryText').textContent = data.app_summary || '';
  document.getElementById('appEmoji').textContent       = guessEmoji(data.app_name, data.app_summary);

  const allFeats = [
    ...(data.core_features     || []),
    ...(data.advanced_features || []),
    ...(data.optional_features || []),
  ];
  const tabs = buildTabList(allFeats);
  document.getElementById('tabCountHint').textContent = tabs.length;

  const container = document.getElementById('featureGroupsContainer');
  container.innerHTML = '';

  const groups = [
    { key: 'core_features',     label: 'Core Features',     cls: 'fg-core',     badge: 'Essential',   autoSel: true  },
    { key: 'advanced_features', label: 'Advanced Features', cls: 'fg-advanced', badge: 'Recommended', autoSel: false },
    { key: 'optional_features', label: 'Optional Features', cls: 'fg-optional', badge: 'Optional',    autoSel: false },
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
      const fid     = g.key + '_' + idx;
      const tabIdx  = feat.tab_index !== undefined ? feat.tab_index % tabs.length : idx % tabs.length;
      const tabName = feat.tab_name || tabs[tabIdx] || ('Tab ' + (tabIdx + 1));
      const tcol    = TAB_COLORS[tabIdx % TAB_COLORS.length];
      const isSel   = g.autoSel;

      if (isSel) {
        selectedFeatures[fid] = { ...feat, fid, groupKey: g.key, tabIndex: tabIdx, tabName };
      }

      const selCls = isSel ? (g.key === 'advanced_features' ? 'sel-advanced' : 'sel-core') : '';
      const card   = document.createElement('div');
      card.className = 'feature-card ' + selCls;
      card.id        = 'card_' + fid;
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
    const cls  = groupKey === 'advanced_features' ? 'sel-advanced' : 'sel-core';
    if (card) card.className = 'feature-card ' + cls;
  }
  updateSidebar(buildTabList(Object.values(selectedFeatures)));
}

function selectAllGroup(groupKey, val) {
  const feats = (currentAnalysis && currentAnalysis[groupKey]) ? currentAnalysis[groupKey] : [];
  const allF  = [
    ...(currentAnalysis.core_features     || []),
    ...(currentAnalysis.advanced_features || []),
    ...(currentAnalysis.optional_features || []),
  ];
  const tabs = buildTabList(allF);
  feats.forEach((feat, idx) => {
    const fid     = groupKey + '_' + idx;
    const tabIdx  = feat.tab_index !== undefined ? feat.tab_index % tabs.length : idx % tabs.length;
    const tabName = feat.tab_name || tabs[tabIdx] || ('Tab ' + (tabIdx + 1));
    const card    = document.getElementById('card_' + fid);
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
  const all  = Object.values(selectedFeatures);
  const core = all.filter(f => f.groupKey === 'core_features').length;
  const adv  = all.filter(f => f.groupKey === 'advanced_features').length;
  const opt  = all.filter(f => f.groupKey === 'optional_features').length;

  document.getElementById('summaryCount').textContent = all.length;
  document.getElementById('pillCore').textContent = 'Core: ' + core;
  document.getElementById('pillAdv').textContent  = 'Advanced: ' + adv;
  document.getElementById('pillOpt').textContent  = 'Optional: ' + opt;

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
    const el  = document.createElement('div');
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
  document.getElementById('featuresPanel').style.display   = 'none';
  document.getElementById('generationPanel').style.display = 'block';
  clearLogs();
  setBtn('confirmBtn', true, 'Generating...');

  try {
    log('[1/3] Optimizing prompt with Gemini...', 'info');
    const optRes  = await fetch('/api/optimize_prompt', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        app_name:          currentAnalysis.app_name,
        app_summary:       currentAnalysis.app_summary,
        selected_features: all
      })
    });
    const optData = await optRes.json();
    if (optData.status !== 'success') throw new Error(optData.message);
    log('Prompt optimized (' + optData.optimized_prompt.length + ' chars)', 'success');

    log('[2/3] Generating Flutter code (Gemini AI)...', 'info');
    const genRes  = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        prompt:   optData.optimized_prompt,
        category: document.getElementById('category').value || 'General'
      })
    });
    const genData = await genRes.json();
    if (genData.status !== 'success') throw new Error(genData.message);

    currentGenerationId = genData.id;
    log('Code generated!', 'success');
    log('Project: ' + genData.project_name + ' | Files: ' + genData.files_count, 'success');

    document.getElementById('downloadZipBtn').disabled = false;
    document.getElementById('downloadApkBtn').disabled = false;
    document.getElementById('actionsPanel').style.display = 'grid';
    log('Click Download APK to start the build process.', 'info');

  } catch (e) {
    log('Error: ' + e.message, 'error');
    alert('Failed: ' + e.message);
  } finally {
    isProcessing = false;
    setBtn('confirmBtn', false, 'Generate App');
  }
}

// ─── APK BUILD ───────────────────────────────────────────────
async function handleDownloadApk() {
  if (!currentGenerationId) return;
  log('Initiating APK build process...', 'info');
  setBtn('downloadApkBtn', true, 'Building...');
  document.getElementById('buildProgressWrap').style.display = 'block';
  try {
    const res  = await fetch('/api/build_apk/' + currentGenerationId, { method: 'POST' });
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
      const res  = await fetch('/api/build_progress/' + id);
      const data = await res.json();
      const pct  = data.percentage || 0;
      document.getElementById('buildProgressBar').style.width = pct + '%';
      document.getElementById('buildPct').textContent         = pct + '%';
      document.getElementById('buildStatusLabel').textContent = data.status || 'Building...';
      if (!data.completed) {
        setBtn('downloadApkBtn', true, 'Building... ' + pct + '%');
      } else {
        clearInterval(pollTimer);
        if (data.success) {
          log('APK build complete!', 'success');
          setBtn('downloadApkBtn', false, 'Download APK');
          document.getElementById('previewBtn').disabled = false;
          window.location.href = '/api/download_apk/' + id;
        } else {
          log('APK build failed: ' + data.error, 'error');
          setBtn('downloadApkBtn', false, 'Retry APK Build');
        }
      }
    } catch (e) {}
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
"""

html_path = os.path.join(BASE, 'templates', 'prompt2flutter_enhanced.html')
js_path   = os.path.join(BASE, 'static',    'prompt2flutter_enhanced.js')

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(HTML)
print(f'HTML written: {html_path} ({HTML.count(chr(10))} lines)')

with open(js_path, 'w', encoding='utf-8') as f:
    f.write(JS)
print(f'JS   written: {js_path} ({JS.count(chr(10))} lines)')

# verify key markers
html_ok = 'featureGroupsContainer' in HTML and 'phoneTabs' in HTML
js_ok   = 'handleAnalyze' in JS and 'TAB_COLORS' in JS and 'selectAllGroup' in JS
print(f'HTML markers OK: {html_ok}')
print(f'JS   markers OK: {js_ok}')
