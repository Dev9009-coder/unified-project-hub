import os
import json
import requests
import re
from dotenv import load_dotenv

load_dotenv()

class OllamaClient:
    def __init__(self):
        """Initialize Ollama client"""
        self.base_url = "http://localhost:11434/api/generate"
        self.model = os.getenv('OLLAMA_MODEL', 'deepseek-coder:6.7b')

    def generate_flutter_app(self, prompt, category):
        """
        Generate a complete Flutter application using Local Ollama DeepSeek
        """
        print(f"[Ollama] Requesting code generation from local server: {self.model}")
        
        system_prompt = """You are an expert Flutter developer. Generate a PRODUCTION-READY, FEATURE-RICH Flutter application with BEAUTIFUL UI.

CRITICAL RULES:
1. Return ONLY valid JSON:
{
  "project_name": "app_name",
  "files": [{"path": "pubspec.yaml", "content": "..."}, ...]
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

3. PUBSPEC.YAML REQUIREMENTS (CRITICAL):
- MUST include: environment: sdk: '>=3.0.0 <4.0.0'
- REQUIRED dependencies with EXACT versions:
  flutter:
    sdk: flutter
  sqflite: ^2.3.0
  path: ^1.9.0
  path_provider: ^2.1.1
  intl: ^0.20.2
  provider: ^6.1.1

4. CRITICAL CODE QUALITY RULES (MUST FOLLOW):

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

Return ONLY the JSON. No extra text."""

        user_content = f"Category: {category}\nPrompt: {prompt}"
        
        full_prompt = f"### System:\n{system_prompt}\n\n### User:\n{user_content}\n\n### Response:\n"

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_ctx": 16384, # Increased context for code gen
                "stop": ["###"]
            }
        }

        try:
            response = requests.post(self.base_url, json=payload, timeout=600) # Long timeout for local gen
            
            if response.status_code != 200:
                # Try fallback if model not found
                if "not found" in response.text.lower():
                     print(f"[Ollama] Model {self.model} not found. Attempting with llama3.2 as backup...")
                     payload["model"] = "llama3.2:latest"
                     response = requests.post(self.base_url, json=payload, timeout=600)

                if response.status_code != 200:
                    return {'success': False, 'error': f"Ollama Error: {response.text}"}
            
            result = response.json()
            content = result.get('response', '')

            # Clean and parse JSON
            try:
                # Remove common AI prefixes/suffixes
                clean_content = content.replace('```json', '').replace('```', '').strip()
                # Find first { and last } to isolate JSON
                start = clean_content.find('{')
                end = clean_content.rfind('}') + 1
                if start != -1 and end != 0:
                    clean_content = clean_content[start:end]
                
                data = json.loads(clean_content)
                
                if 'files' not in data:
                     return {'success': False, 'error': "Ollama generated JSON but 'files' key is missing."}

                return {
                    'success': True,
                    'project_name': data.get('project_name', 'flutter_app'),
                    'files': data.get('files', [])
                }
            except json.JSONDecodeError:
                return {'success': False, 'error': f"Failed to parse JSON from Ollama. Length: {len(content)}"}

        except Exception as e:
            return {'success': False, 'error': f"Ollama Connection Error: {str(e)}"}
