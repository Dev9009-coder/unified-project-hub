"""
Gemini AI Client for Flutter App Analysis and Generation
Robust implementation using Tagged-Text format instead of fragile JSON.
"""

import os
import json
import time
import re
from dotenv import load_dotenv

load_dotenv()

try:
    from google import genai
    HAS_NEW_SDK = True
except ImportError:
    HAS_NEW_SDK = False

class GeminiClient:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        self.model = os.getenv('GEMINI_MODEL', 'models/gemini-2.0-flash')
        
        # Fallback models
        self.fallback_models = os.getenv('GEMINI_FALLBACK_MODELS', 'models/gemini-1.5-flash').split(',')
        self.fallback_models = [m.strip() for m in self.fallback_models if m.strip()]

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file")

        if HAS_NEW_SDK:
            self.new_client = genai.Client(api_key=self.api_key)
        else:
            raise ImportError("Please install 'google-genai' package.")

    def _generate_text(self, prompt_text, config=None):
        """Internal method with retry logic and exponential backoff."""
        models_to_try = [self.model] + self.fallback_models
        last_exception = None

        for model_name in models_to_try:
            # Retry each model up to 3 times with exponential backoff for rate limits
            retry_delays = [5, 15, 30]
            for retry in range(3):
                try:
                    gen_config = config if config else {}
                    print(f"  [Gemini] Trying {model_name} (attempt {retry+1}/3)...")
                    response = self.new_client.models.generate_content(
                        model=model_name,
                        contents=prompt_text,
                        config=gen_config
                    )
                    if hasattr(response, 'text') and response.text:
                        return response.text.strip()
                    if hasattr(response, 'candidates') and response.candidates:
                        parts = response.candidates[0].content.parts
                        if parts and hasattr(parts[0], 'text'):
                            return parts[0].text.strip()
                except Exception as e:
                    last_exception = e
                    err_str = str(e).lower()
                    is_rate_limit = any(x in err_str for x in ['resource_exhausted', 'quota', '429'])
                    is_not_found = any(x in err_str for x in ['404', 'not found', 'not_found'])
                    
                    if is_not_found:
                        print(f"  [Gemini] Model {model_name} not found, skipping.")
                        break  # Skip to next model immediately
                    
                    if is_rate_limit and retry < 2:
                        wait = retry_delays[retry]
                        print(f"  [Gemini] Rate limited on {model_name}, waiting {wait}s...")
                        time.sleep(wait)
                        continue
                    
                    # For other errors or final retry, move to next model
                    print(f"  [Gemini] Error on {model_name}: {str(e)[:100]}")
                    break
                    
        raise Exception(f"Gemini Error: {last_exception}")

    def list_models(self):
        try:
            models = self.new_client.models.list()
            return [m.name for m in models if hasattr(m, 'name')]
        except: return []

    def analyze_app_idea(self, user_input, category="General"):
        """Analyze app idea and return features organized into 4-5 navigation tabs."""
        system_prompt = """You are a Flutter app architect. Analyze the app idea and plan a clean 4-5 tab app.

Rules:
1. Design EXACTLY 4 or 5 bottom navigation tabs. Each tab should be simple and focused.
2. Assign every feature to one tab using tab_name and tab_index (0-based).
3. Keep each tab simple — 1-3 features max per tab.
4. Use simple, standard Flutter widgets only (no complex dependencies).
5. Return ONLY valid JSON in this exact format:

{
  "app_name": "AppName",
  "app_summary": "One sentence summary.",
  "tabs": [
    {"index": 0, "name": "Home",      "icon": "home"},
    {"index": 1, "name": "Dashboard", "icon": "dashboard"},
    {"index": 2, "name": "History",   "icon": "history"},
    {"index": 3, "name": "Settings",  "icon": "settings"}
  ],
  "core_features": [
    {
      "title": "Feature Name",
      "user_perspective": "What the user can do",
      "technical_perspective": "How it is built (SQLite, ListView, etc.)",
      "tab_name": "Home",
      "tab_index": 0
    }
  ],
  "advanced_features": [
    {
      "title": "Feature Name",
      "user_perspective": "What the user can do",
      "technical_perspective": "How it is built",
      "tab_name": "Dashboard",
      "tab_index": 1
    }
  ],
  "optional_features": [
    {
      "title": "Feature Name",
      "user_perspective": "What the user can do",
      "technical_perspective": "How it is built",
      "tab_name": "Settings",
      "tab_index": 3
    }
  ]
}

IMPORTANT: Every feature MUST have tab_name and tab_index. Return ONLY the JSON."""
        try:
            content = self._generate_text(
                f"{system_prompt}\n\nCategory: {category}\nApp Idea: {user_input}",
                config={"response_mime_type": "application/json"}
            )
            parsed = json.loads(content)
            return {'success': True, **parsed}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def generate_flutter_app(self, prompt, category):
        """
        Generate Flutter code using a ROBUST Tagged-Text format.
        JSON often fails with long code, so we use custom tags.
        """
        system_prompt = """You are a senior Flutter developer. Generate a complete, production-ready app.
        
CRITICAL FORMAT RULES:
1. Start with [PROJECT_NAME] name [/PROJECT_NAME]
2. For each file, use this exact format:
[FILE: path/to/file.dart]
... file content here ...
[/FILE]

3. Required Files: 
   - pubspec.yaml
   - lib/main.dart
   - lib/models/enums.dart (Centralize ALL enums here)
   - lib/utils/extensions.dart (Centralize ALL extensions here)
   - models, screens, providers, services, db_helper.

4. Use Material 3, SQLite, and beautiful UI.
5. NO markdown code blocks like ```dart. Just the tags.
6. PROJECT CONFIGURATION (CRITICAL):
   - **DO NOT GENERATE `pubspec.yaml`, `AndroidManifest.xml`, or `MainActivity.kt`**. The builder provides these.
   - Focus 100% of your energy on the `lib/` directory.
   - **STRICT PACKAGE WHITELIST**: You may ONLY use: `provider`, `sqflite`, `fl_chart`, `intl`, `uuid`, `path`, `path_provider`, `google_fonts`, `font_awesome_flutter`.
   - **BANNED PACKAGES**: NEVER use `go_router`, `firebase`, `just_audio`, `video_player`, `table_calendar`, `cached_network_image`.
   - **UI & ROUTING**: Use standard `Navigator.push` (NOT `context.go`). Use standard `CircularProgressIndicator` (NOT `LoadingIndicator` unless you generate it).

7. CRITICAL CODE QUALITY RULES:
   - ALL imports MUST reside at the VERY TOP of the file. No imports allowed later in the file.
   - Use `package:project_name/...` for all internal project imports.
   - **NO MISSING FILES**: If you import `lib/utils/extensions.dart` or `lib/widgets/loading_indicator.dart`, you MUST generate them.
   - **COLOR SYNTAX**: Use `Colors.blue` or `Color(0xFF...)`. NEVER use `Color.shade400` (this doesn't exist).
   - Use `CardThemeData` (NOT `CardTheme`) and `WidgetStateProperty` (NOT `MaterialState`).
   - Centralize all enums in `lib/models/enums.dart`.
   - Use 'id' for identifiers (never 'uid').
   - **NO DOT-SHORTHANDS**: NEVER use experimental dot-shorthand syntax like `.fromSeed(...)`, `.center`, `.start`, `.bold`. ALWAYS write the full qualifier: `ColorScheme.fromSeed(...)`, `MainAxisAlignment.center`, `CrossAxisAlignment.start`, `FontWeight.bold`. This feature is not supported and causes build failures.
   - **DART 3 ENUMS**: NEVER use `toString().split('.').last` to get the enum name. Use `.name` (e.g. `frequency.name`). This is built-in since Dart 2.15.
   - **ENUM EXTENSIONS**: When you define enums in `lib/models/enums.dart`, do NOT add a `toShortString()` extension that calls `toString().split('.').last`. Instead write: `String get label => name;` OR just use `.name` directly in calling code.
   - **STRING EXTENSIONS**: If you call `.capitalize()` on a String, you MUST define it in `lib/utils/extensions.dart` as: `extension StringExt on String { String capitalize() { if (isEmpty) return this; return '${this[0].toUpperCase()}${substring(1).toLowerCase()}'; } }`
   - **SWITCH EXHAUSTIVENESS (Dart 3)**: Every `switch` on an enum MUST be exhaustive. Always add a `default: break;` case, OR cover every enum value.
   - **MISSING IMPORTS**: If a screen calls `.capitalize()` from `extensions.dart`, that screen MUST have `import 'package:APPNAME/utils/extensions.dart';` at the top.

8. TAB STRUCTURE — MANDATORY:
   - The app MUST use a `BottomNavigationBar` with EXACTLY 4 or 5 tabs.
   - Each tab corresponds to one top-level screen (e.g. HomeScreen, DashboardScreen, HistoryScreen, SettingsScreen).
   - Each screen should be SIMPLE — one focused feature, a list or a form, nothing complex.
   - In `lib/main.dart`: Use a `StatefulWidget` with `BottomNavigationBar` and `IndexedStack` or `body: _screens[_currentIndex]`.
   - Name the screens clearly: Tab1Screen, Tab2Screen, etc., or use the tab names from the prompt.
   - KEEP IT SIMPLE — the goal is a clean, error-free APK.

9. VALIDATION CHECKLIST:
   ✓ Are there any banned packages (go_router, firebase, etc.) imported? (NO)
   ✓ Is `Navigator` used instead of `GoRouter`? (YES)
   ✓ Are all internal imports generated as [FILE:...] blocks? (YES)
   ✓ Does the app have a BottomNavigationBar with 4-5 tabs? (YES)
   ✓ Is every tab screen simple and self-contained? (YES)

Example:
[PROJECT_NAME] my_app [/PROJECT_NAME]
[FILE: lib/main.dart]
import 'package:flutter/material.dart';
void main() => runApp(MyApp());
...
[/FILE]"""

        user_msg = f"Category: {category}\nGoal: {prompt}\n\nGenerate source code now using the [FILE] tags."

        try:
            content = self._generate_text(f"{system_prompt}\n\n{user_msg}")
            
            # --- Robust Parser ---
            # 1. Extract Project Name
            proj_match = re.search(r'\[PROJECT_NAME\]\s*(.*?)\s*\[/PROJECT_NAME\]', content)
            project_name = proj_match.group(1).strip() if proj_match else 'flutter_app'
            
            # 2. Extract Files
            files = []
            file_blocks = re.findall(r'\[FILE:\s*(.*?)\]\s*(.*?)\s*\[/FILE\]', content, re.DOTALL)
            
            for path, code in file_blocks:
                # Basic cleaning
                clean_path = path.strip().replace('`', '')
                clean_code = code.strip()
                files.append({
                    'path': clean_path,
                    'content': clean_code
                })
            
            if not files:
                return {'success': False, 'error': "No files were extracted. Gemini might have failed to use the tags."}
                
            return {
                'success': True,
                'project_name': project_name,
                'files': files
            }
            
        except Exception as e:
            return {'success': False, 'error': f"Generation error: {str(e)}"}
    def optimize_prompt_for_grok(self, app_name, app_summary, selected_features):
        """
        Create a detailed coding prompt for a Flutter app based on features.
        Groups features by tab so the code generator knows the exact tab structure.
        """
        system_prompt = (
            "You are an expert Flutter prompt engineer. "
            "Create a concise, detailed coding prompt for a Flutter code generator AI. "
            "The app MUST use BottomNavigationBar with 4-5 tabs. Mention each tab by name and its features. "
            "Keep the prompt focused and APK-build-friendly."
        )

        # Group features by tab
        tabs_dict = {}
        for feature in selected_features:
            tname = feature.get('tab_name', 'Main')
            tidx  = feature.get('tab_index', 0)
            key   = f"{tidx}:{tname}"
            if key not in tabs_dict:
                tabs_dict[key] = {'name': tname, 'index': tidx, 'features': []}
            tabs_dict[key]['features'].append(feature['title'])

        tabs_sorted = sorted(tabs_dict.values(), key=lambda x: x['index'])

        tab_text = ""
        for tab in tabs_sorted:
            feats = ", ".join(tab['features'])
            tab_text += f"\n  Tab {tab['index']+1} — {tab['name']}: {feats}"

        features_text = ""
        for idx, feature in enumerate(selected_features, 1):
            features_text += (
                f"\n{idx}. [{feature.get('tab_name','Main')}] {feature['title']}: "
                f"{feature['user_perspective']} "
                f"(Tech: {feature['technical_perspective']})"
            )

        user_msg = (
            f"App Name: {app_name}\n"
            f"Summary: {app_summary}\n\n"
            f"TAB STRUCTURE (4-5 tabs using BottomNavigationBar):{tab_text}\n\n"
            f"ALL SELECTED FEATURES:{features_text}\n\n"
            f"Generate a complete Flutter coding prompt that includes the tab structure above "
            f"and keeps each screen simple."
        )

        try:
            prompt = self._generate_text(f"{system_prompt}\n\n{user_msg}")
            return {'success': True, 'optimized_prompt': prompt}
        except Exception as e:
            return {'success': False, 'error': str(e)}
