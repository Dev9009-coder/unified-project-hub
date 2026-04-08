"""
Grok AI Client for Flutter Code Generation
Uses xAI's Grok API to generate complete Flutter applications
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()


class GrokClient:
    def __init__(self):
        """Initialize Grok or Groq AI client"""
        self.api_key = os.getenv('GROK_API_KEY')
        
        # Detect if it's a Groq key or xAI key
        if self.api_key and self.api_key.startswith('gsk_'):
            print("[System] Groq key detected. Using Groq API.")
            self.base_url = "https://api.groq.com/openai/v1/chat/completions"
            self.model = "llama-3.3-70b-versatile" # Stable Groq model
        else:
            self.base_url = "https://api.x.ai/v1/chat/completions"
            self.model = "grok-beta"
        
        if not self.api_key or self.api_key == 'xai-your-grok-api-key-here':
            raise ValueError(
                "GROK_API_KEY not configured. "
                "Please set it in .env file with your xAI API key."
            )
    
    def generate_flutter_app(self, prompt, category):
        """
        Generate a complete Flutter application using Grok AI
        
        Args:
            prompt: Detailed prompt for app generation
            category: App category
            
        Returns:
            dict: {
                'success': bool,
                'project_name': str,
                'files': list,
                'error': str (if failed)
            }
        """
        print(f"[Grok AI] Requesting code generation: {self.model}")
        
        system_prompt = """You are an expert Flutter developer. Generate a PRODUCTION-READY, FEATURE-RICH Flutter application with BEAUTIFUL UI.

CRITICAL RULES:
1. Return ONLY valid JSON in this exact format:
{
  "project_name": "app_name",
  "files": [
    {"path": "pubspec.yaml", "content": "..."},
    {"path": "lib/main.dart", "content": "..."},
    ...
  ]
}

2. CODING STANDARDS - ERROR-FREE CODE:
   - ALWAYS initialize WidgetsFlutterBinding: add 'WidgetsFlutterBinding.ensureInitialized();' at start of main().
   - SQLite: ALWAYS import 'package:sqflite/sqflite.dart' AND 'package:path/path.dart'.
   - Database Path: ALWAYS use join(await getDatabasesPath(), 'app_database.db').
   - Models: Use unique IDs for items and clear 'toMap()' / 'fromMap()' methods.
   - NO missing imports. ALWAYS include 'package:flutter/material.dart', 'dart:convert', and 'dart:async'.
   - Screens: ALWAYS use 'MaterialPageRoute(builder: (context) => YourScreen())' for navigation.
   - UI: Use 'ListView.builder' for large lists and 'SingleChildScrollView' for forms.
   - Error Handling: Use try-catch blocks for ALL database operations.
   - Null Safety: Use '?' for optional fields.
   - TAB STRUCTURE (MANDATORY): The app MUST use BottomNavigationBar with EXACTLY 4 or 5 tabs. Use StatefulWidget in main.dart with _currentIndex and body switching between screens. Each tab = one simple screen. Use IndexedStack or direct body assignment.
   - KEEP IT SIMPLE: Each tab screen should have ONE focused feature. Avoid complex logic inside tabs.
   - DART SYNTAX (CRITICAL): NEVER use dot-shorthand syntax (e.g., `.fromSeed(...)`, `.center`, `.start`). ALWAYS write the full class/enum name (e.g., `ColorScheme.fromSeed(...)`, `MainAxisAlignment.center`, `CrossAxisAlignment.start`). This experimental feature is NOT enabled and will cause build failures.
   - DART 3 ENUMS (CRITICAL): NEVER use `toString().split('.').last` to get enum name. Use `.name` directly (e.g., `myEnum.name`). Built-in since Dart 2.15.
   - ENUM EXTENSIONS: Never write `toShortString()` that calls `toString().split('.')`. Instead use `.name` or add `String get label => name;`.
   - STRING CAPITALIZE: If you call `.capitalize()` on any String, ALWAYS define it in `lib/utils/extensions.dart`: `extension StringExt on String { String capitalize() { if (isEmpty) return this; return '${this[0].toUpperCase()}${substring(1).toLowerCase()}'; } }`. ANY screen calling `.capitalize()` MUST import `package:APPNAME/utils/extensions.dart`.
   - SWITCH EXHAUSTIVENESS: In Dart 3, switch on enum must cover ALL values OR have a `default:` case. ALWAYS add `default: break;` as the last case in every enum switch.
   - IMPORT COMPLETENESS: Every file that uses `.capitalize()`, `.toShortString()`, or any custom extension MUST import the file where that extension is defined.

3. REQUIRED FILES:
   - pubspec.yaml (with SDK constraint: sdk: '>=3.0.0 <4.0.0')
   - lib/main.dart
   - lib/models/*.dart (data models)
   - lib/screens/*.dart (UI screens)
   - lib/db/database_helper.dart (SQLite database)

4. ALLOWED PACKAGES ONLY:
    dependencies:
      flutter:
        sdk: flutter
      sqflite: ^2.3.0
      path: ^1.9.0
      path_provider: ^2.1.1
      intl: ^0.20.2
      provider: ^6.1.1

5. ANDROID MANIFEST (CRITICAL FOR BUILD SUCCESS):
   - DO NOT use android:name="io.flutter.app.FlutterApplication" in <application> tag
   - MUST add <meta-data android:name="flutterEmbedding" android:value="2" /> inside <application>
   - MainActivity must extend io.flutter.embedding.android.FlutterActivity (NOT io.flutter.app.FlutterActivity)


6. FORBIDDEN: Do NOT use riverpod, hive, or any generator/build_runner based packages. Stick to standard sqflite and provider.

7. CRITICAL CODE QUALITY RULES (MUST FOLLOW):

A. IMPORTS - ONLY import files you ACTUALLY generate:
   - Before adding ANY import statement, verify that file exists in your files array
   - NO imports to non-existent files (e.g., no fcm_service.dart unless you create it)
   - NO Firebase/FCM/Cloud services unless explicitly requested by user
   - Every 'import package:app_name/...' MUST have a corresponding file in your files list

B. SYNTAX - Use correct Dart/Flutter syntax:
   - Use lowercase: left(), right() (NOT Left(), Right())
   - Use correct parameter names (e.g., SnackBarThemeData has contentTextStyle, not padding)
   - NO code generation files (.g.dart, @HiveType, @freezed, etc.)
   - Use 'dartz' package correctly: Either<Failure, T> with left() and right()
   
C. SIMPLICITY - Keep it simple:
   - Use basic sqflite + provider + material design
   - NO complex state management (no riverpod hooks, no bloc, keep it simple)
   - NO Firebase unless explicitly requested
   - Use simple MaterialApp with named routes or GoRouter if needed
   - NO external APIs unless explicitly requested
   
D. COMPLETENESS - Everything must be defined:
   - Every imported file MUST exist in your files array
   - Every referenced class MUST be defined somewhere
   - Every provider MUST be created and exported
   - Every type MUST be imported or defined
   - NO references to undefined variables, functions, or classes

E. VALIDATION CHECKLIST (Review before returning):
   ✓ Do all import statements point to files I actually created?
   ✓ Are all types defined or imported correctly?
   ✓ Do all methods exist and have correct signatures?
   ✓ Is the syntax correct (lowercase left/right, correct parameter names)?
   ✓ Are there no .g.dart or code generation files?
   ✓ Is every class, function, and variable defined?

Return ONLY the JSON. No markdown, no code blocks, no extra text."""

        user_content = f"""Category: {category}

Prompt: {prompt}

Generate a complete, production-ready Flutter application following all the coding standards above."""

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            "temperature": 0.7,
            "max_tokens": 16000,
            "stream": False
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        try:
            print(f"[Grok AI] Sending request to xAI API...")
            response = requests.post(
                self.base_url,
                json=payload,
                headers=headers,
                timeout=300  # 5 minutes timeout
            )
            
            if response.status_code != 200:
                error_msg = f"Grok API Error {response.status_code}: {response.text}"
                print(f"[Grok AI] ❌ {error_msg}")
                return {
                    'success': False,
                    'error': error_msg
                }
            
            result = response.json()
            
            # Extract content from response
            if 'choices' not in result or len(result['choices']) == 0:
                return {
                    'success': False,
                    'error': 'No response from Grok API'
                }
            
            content = result['choices'][0]['message']['content']
            
            # Clean and parse JSON
            try:
                # Remove markdown code blocks if present
                clean_content = content.replace('```json', '').replace('```', '').strip()
                
                # Find first { and last } to isolate JSON
                start = clean_content.find('{')
                end = clean_content.rfind('}') + 1
                
                if start != -1 and end != 0:
                    clean_content = clean_content[start:end]
                
                data = json.loads(clean_content)
                
                # Validate structure
                if 'project_name' not in data or 'files' not in data:
                    return {
                        'success': False,
                        'error': "Grok generated JSON but missing 'project_name' or 'files' key."
                    }
                
                if not isinstance(data['files'], list) or len(data['files']) == 0:
                    return {
                        'success': False,
                        'error': "Grok generated JSON but 'files' is empty or not a list."
                    }
                
                print(f"[Grok AI] ✓ Successfully generated {len(data['files'])} files")
                
                return {
                    'success': True,
                    'project_name': data.get('project_name', 'flutter_app'),
                    'files': data.get('files', [])
                }
                
            except json.JSONDecodeError as e:
                return {
                    'success': False,
                    'error': f"Failed to parse JSON from Grok AI: {str(e)}"
                }
        
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'error': 'Grok API request timed out after 5 minutes'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Grok API connection error: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Grok AI error: {str(e)}'
            }

    def optimize_prompt(self, app_name, app_summary, selected_features):
        """
        Grok version of prompt optimization (fallback for Gemini)
        """
        system_prompt = """You are an expert prompt engineer. Your task is to convert a list of features into a HIGHLY DETAILED, COMPREHENSIVE prompt for an AI coder to generate a production-ready Flutter app.

        GOALS:
        1. Be extremely specific about UI/UX (Material 3, gradients, animations).
        2. Detail all data models and SQLite table structures.
        3. Specify exactly how navigation and state management should work.
        4. Include all necessary packages and their versions.
        5. Emphasize error-handling and sample data for immediate use.

        Make the final prompt so detailed that no information is left out for the code generator."""

        features_text = ""
        for idx, feature in enumerate(selected_features, 1):
            features_text += f"\n{idx}. **{feature['title']}**\n"
            features_text += f"   - User Need: {feature['user_perspective']}\n"
            features_text += f"   - Implementation: {feature['technical_perspective']}\n"
        
        user_message = f"""App Name: {app_name}
        App Summary: {app_summary}
        Selected Features:{features_text}

        Create a comprehensive, production-ready prompt for generating this Flutter application."""

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.7
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        try:
            print(f"[Grok AI] Optimizing prompt (Fallback)...")
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=60)
            if response.status_code != 200:
                return {'success': False, 'error': f"Grok API Error: {response.status_code}"}
            
            result = response.json()
            content = result['choices'][0]['message']['content']
            return {'success': True, 'optimized_prompt': content}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def analyze_app_idea(self, user_input, category="General"):
        """
        Analyze app idea using Grok (fallback for Gemini)
        """
        system_prompt = """Analyze the user's app idea and break it down into a structured JSON feature list.
        
        REQUIRED JSON FORMAT:
        {
          "app_name": "Short Descriptive Name",
          "app_summary": "One paragraph summary",
          "core_features": [{"title": "Feature Name", "user_perspective": "What user gets", "technical_perspective": "How to implement"}],
          "advanced_features": [...],
          "optional_features": [...]
        }
        
        Return ONLY valid JSON."""

        user_message = f"Category: {category}\nApp Idea: {user_input}"

        if "groq" in self.base_url:
            system_prompt += " Your response must be valid JSON in the specified format without any markdown or conversational filler."

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.5,
            "response_format": {"type": "json_object"}
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        try:
            print(f"[Grok AI] Analyzing idea (Fallback)...")
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=60)
            if response.status_code != 200:
                return {'success': False, 'error': f"Grok API Error: {response.status_code}"}
            
            result = response.json()
            content = result['choices'][0]['message']['content']
            data = json.loads(content)
            return {'success': True, **data}
        except Exception as e:
            return {'success': False, 'error': str(e)}
