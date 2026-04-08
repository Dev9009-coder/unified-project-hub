"""
Prompt2Flutter - Main Flask Application
Generates Flutter apps from prompts using Groq AI, builds APKs, and provides preview/download.
"""

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from ollama_client import OllamaClient
from gemini_client import GeminiClient
from grok_client import GrokClient
from flutter_builder import FlutterBuilder
from prompt2flutter_db import Database
import os
import json
import threading
from datetime import datetime
import traceback

app = Flask(__name__)

# Initialize components
db = Database()
ai_client = OllamaClient()
gemini_client = None  # Initialize on first use (optional dependency)
grok_client = None  # Initialize on first use (optional dependency)
flutter_builder = FlutterBuilder()

# Global progress trackers
build_progress = {} # {generation_id: {'percentage': int, 'status': str, 'completed': bool, 'result': dict}}
generation_progress = {} # {generation_id: {'status': str, 'completed': bool, 'success': bool, 'error': str, 'result': dict}}

# Use absolute path for generated_apps (relative to project root, not page-ui-main)
GENERATED_APPS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'generated_apps')
os.makedirs(GENERATED_APPS_DIR, exist_ok=True)
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)


@app.route('/')
def index():
    """Render enhanced main page with Gemini analysis"""
    return render_template('prompt2flutter_enhanced.html')


@app.route('/classic')
def classic():
    """Render classic version without Gemini"""
    return render_template('prompt2flutter.html')


@app.route('/api/analyze_idea', methods=['POST'])
def analyze_idea():
    """
    STEP 1: Analyze app idea using Gemini and return feature breakdown
    
    Request JSON:
    {
        "user_input": "Create a fitness tracker app...",
        "category": "Fitness"
    }
    
    Response JSON:
    {
        "status": "success",
        "app_name": "fitness_tracker",
        "app_summary": "A comprehensive fitness tracking app...",
        "core_features": [...],
        "advanced_features": [...],
        "optional_features": [...]
    }
    """
    global gemini_client
    
    try:
        data = request.get_json()
        user_input = data.get('user_input', '').strip()
        category = data.get('category', 'General')
        
        if not user_input:
            return jsonify({
                'status': 'error',
                'message': 'Please enter an app idea or description'
            }), 400
        
        # Initialize Gemini client if not already done
        if gemini_client is None:
            try:
                gemini_client = GeminiClient()
            except ValueError as e:
                return jsonify({
                    'status': 'error',
                    'message': str(e)
                }), 500
        # Verify configured model is available
        try:
            available_models = gemini_client.list_models()
            configured = gemini_client.model
            if configured not in available_models:
                return jsonify({
                    'status': 'error',
                    'message': f'Configured Gemini model "{configured}" not available. Available models: {available_models}. Set GEMINI_MODEL in .env to one of these.'
                }), 500
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Could not list Gemini models: {str(e)}'
            }), 500

        print(f"[Gemini] Analyzing app idea: {user_input[:50]}...")

        # Analyze idea using Gemini
        result = gemini_client.analyze_app_idea(user_input, category)
        
        if not result['success']:
            # If Gemini reports quota/resource exhausted, return 429 with Retry-After when available
            err = result['error'] or ''
        if not result['success']:
            err = str(result.get('error', ''))
            low = err.lower()
            
            # Check for ANY signs of quota or rate limiting 
            is_quota_error = any(x in low for x in ['quota', 'resource_exhausted', '429', 'limit', 'exhausted'])
            
            if is_quota_error:
                print(f"[Gemini] Quota limit detected! Triggering secondary AI fallback (Groq/Grok)...")
                
                try:
                    global grok_client
                    if grok_client is None:
                        grok_client = GrokClient()
                    
                    grok_result = grok_client.analyze_app_idea(user_input, category)
                    
                    if grok_result['success']:
                        print(f"[Fallback AI] ✓ Analysis successful!")
                        return jsonify({
                            'status': 'success',
                            **grok_result
                        })
                    else:
                        print(f"[Fallback AI] ✗ Also failed: {grok_result['error']}")
                except Exception as ge:
                    print(f"[ERROR] Fallback system failure: {str(ge)}")

            return jsonify({
                'status': 'error',
                'message': f"Analysis failed. Primary (Gemini) hit quota and Fallback failed: {err}"
            }), 500
        
        print(f"[Gemini] ✓ Idea analyzed!")
        
        return jsonify({
            'status': 'success',
            **result
        })
        
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/api/gemini_models')
def gemini_models():
    """List available Gemini models (useful for picking GEMINI_MODEL)."""
    global gemini_client
    try:
        if gemini_client is None:
            gemini_client = GeminiClient()
        models = gemini_client.list_models()
        return jsonify({'status': 'success', 'models': models})
    except Exception as e:
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/optimize_prompt', methods=['POST'])
def optimize_prompt():
    """
    STEP 2: Optimize selected features into Grok-ready prompt
    
    Request JSON:
    {
        "app_name": "fitness_tracker",
        "app_summary": "...",
        "selected_features": [...]
    }
    
    Response JSON:
    {
        "status": "success",
        "optimized_prompt": "Complete detailed prompt for Grok..."
    }
    """
    global gemini_client
    
    try:
        data = request.get_json()
        app_name = data.get('app_name', '')
        app_summary = data.get('app_summary', '')
        selected_features = data.get('selected_features', [])
        
        if not app_name or not selected_features:
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields'
            }), 400
        
        # Initialize Gemini client if needed
        if gemini_client is None:
            try:
                gemini_client = GeminiClient()
            except ValueError as e:
                return jsonify({
                    'status': 'error',
                    'message': str(e)
                }), 500
        # Verify configured model is available
        try:
            available_models = gemini_client.list_models()
            configured = gemini_client.model
            if configured not in available_models:
                return jsonify({
                    'status': 'error',
                    'message': f'Configured Gemini model "{configured}" not available. Available models: {available_models}. Set GEMINI_MODEL in .env to one of these.'
                }), 500
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Could not list Gemini models: {str(e)}'
            }), 500

        print(f"[Gemini] Optimizing prompt for {len(selected_features)} features...")

        # Optimize prompt
        result = gemini_client.optimize_prompt_for_grok(
            app_name,
            app_summary,
            selected_features
        )
        
        if not result['success']:
            # Handle quota similarly for optimize endpoint
            err = result['error'] or ''
            low = err.lower()
            
            if 'quota' in low or 'resource_exhausted' in low or '429' in low:
                print(f"[Gemini] Quota hit! Falling back to Grok AI for prompt optimization...")
                
                # Try Grok AI as fallback
                try:
                    global grok_client
                    if grok_client is None:
                        grok_client = GrokClient()
                    
                    grok_result = grok_client.optimize_prompt(app_name, app_summary, selected_features)
                    
                    if grok_result['success']:
                        print(f"[Grok AI] ✓ Prompt optimized successfully as fallback!")
                        return jsonify({
                            'status': 'success',
                            'optimized_prompt': grok_result['optimized_prompt']
                        })
                    else:
                        print(f"[Grok AI] ✗ Fallback failed: {grok_result['error']}")
                except Exception as ge:
                    print(f"[ERROR] Grok fallback failed: {str(ge)}")

            # If fallback failed or it wasn't a quota error, return Gemini error
            return jsonify({
                'status': 'error',
                'message': f"Primary (Gemini) failed and no fallback available: {err}"
            }), 500
        
        print(f"[Gemini] ✓ Prompt optimized!")
        
        return jsonify({
            'status': 'success',
            'optimized_prompt': result['optimized_prompt']
        })
        
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/api/generate', methods=['POST'])
def generate_code():
    """
    Generate Flutter code from prompt (Stage 1) - Now Asynchronous
    """
    global gemini_client, grok_client
    try:
        data = request.get_json()
        prompt = data.get('prompt', '').strip()
        category = data.get('category', 'General')
        
        if not prompt:
            return jsonify({'status': 'error', 'message': 'Please enter a prompt'}), 400

        # Create initial record in DB to get an ID
        generation_id = db.create_generation(
            prompt=prompt,
            category=category,
            project_name='generating...',
            files_json='[]'
        )

        # Initialize progress
        generation_progress[generation_id] = {
            'status': 'Starting AI generation...',
            'completed': False,
            'success': False
        }

        # Start worker thread
        thread = threading.Thread(target=generation_worker, args=(generation_id, prompt, category))
        thread.daemon = True
        thread.start()

        return jsonify({
            'status': 'started',
            'id': generation_id,
            'message': 'Generation started in background'
        })
        
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': f'Server error: {str(e)}'}), 500

def generation_worker(generation_id, prompt, category):
    """Background worker for AI code generation and file writing"""
    global gemini_client, grok_client
    
    def update_status(status):
        if generation_id in generation_progress:
            generation_progress[generation_id]['status'] = status

    try:
        # Step 1: AI Generation
        update_status("AI is generating code (this may take 1-3 minutes)...")
        
        generation_result = None
        errors = []
        
        # Priority: Gemini AI → Grok AI → Ollama (local)
        
        # Try 1: Gemini AI
        print(f"[{generation_id}] Attempting Gemini AI...")
        try:
            if gemini_client is None: gemini_client = GeminiClient()
            res = gemini_client.generate_flutter_app(prompt, category)
            if res.get('success'): generation_result = res
            else: errors.append(f"Gemini: {res.get('error')}")
        except Exception as e: errors.append(f"Gemini Exception: {str(e)}")
        
        # Try 2: Grok AI Fallback
        if not generation_result:
            update_status("Gemini failed, trying Grok AI...")
            print(f"[{generation_id}] Attempting Grok AI...")
            try:
                if grok_client is None: grok_client = GrokClient()
                res = grok_client.generate_flutter_app(prompt, category)
                if res.get('success'): generation_result = res
                else: errors.append(f"Grok: {res.get('error')}")
            except Exception as e: errors.append(f"Grok Exception: {str(e)}")

        # Try 3: Ollama local fallback
        if not generation_result:
            update_status("Grok failed, trying Ollama (local)...")
            print(f"[{generation_id}] Attempting Ollama...")
            try:
                res = ai_client.generate_flutter_app(prompt, category)
                if res.get('success'): generation_result = res
                else: errors.append(f"Ollama: {res.get('error')}")
            except Exception as e: errors.append(f"Ollama Exception: {str(e)}")

        if not generation_result:
            err_msg = "All generation methods failed:\n" + "\n".join(errors)
            generation_progress[generation_id] = {'completed': True, 'success': False, 'error': err_msg}
            return

        # Step 2: Process Result
        update_status("Finalizing project structure and writing files...")
        project_name = flutter_builder.sanitize_project_name(generation_result['project_name'])
        files = generation_result['files']
        
        # Update DB with real project name and files
        db.update_generation_files(generation_id, project_name, json.dumps(files))
        
        # Write files
        project_path = os.path.join(GENERATED_APPS_DIR, str(generation_id), project_name)
        flutter_builder.write_project_files(project_path, files)
        db.update_project_path(generation_id, project_path)
        
        # Completion
        generation_progress[generation_id] = {
            'status': 'Code generated successfully!',
            'completed': True,
            'success': True,
            'project_name': project_name,
            'files_count': len(files),
            'id': generation_id
        }
        print(f"✓ [{generation_id}] Asynchronous generation complete!")

    except Exception as e:
        traceback.print_exc()
        generation_progress[generation_id] = {
            'completed': True,
            'success': False,
            'error': f"Worker Fatal Error: {str(e)}"
        }

@app.route('/api/generate_progress/<int:generation_id>')
def get_generation_progress(generation_id):
    """Check background generation status"""
    return jsonify(generation_progress.get(generation_id, {
        'status': 'Waiting...',
        'completed': False,
        'success': False
    }))


def build_worker(generation_id, project_path):
    """Background worker for building APK"""
    def progress_callback(percentage, status):
        build_progress[generation_id] = {
            'percentage': percentage,
            'status': status,
            'completed': False,
            'success': False
        }
    
    try:
        result = flutter_builder.build_apk(project_path, progress_callback=progress_callback)
        if result['success']:
            db.update_apk_path(generation_id, result['apk_path'])
            build_progress[generation_id] = {
                'percentage': 100,
                'status': 'Build Complete!',
                'completed': True,
                'success': True,
                'apk_url': f'/api/download_apk/{generation_id}'
            }
        else:
            build_progress[generation_id] = {
                'percentage': 100,
                'status': f"Build Failed: {result['error']}",
                'completed': True,
                'success': False,
                'error': result['error']
            }
    except Exception as e:
        build_progress[generation_id] = {
            'percentage': 100,
            'status': f"Build Error: {str(e)}",
            'completed': True,
            'success': False,
            'error': str(e)
        }


@app.route('/api/build_apk/<int:generation_id>', methods=['POST'])
def build_apk(generation_id):
    """
    Build APK for generated project (Stage 2) - Runs in background thread
    """
    try:
        generation = db.get_generation(generation_id)
        
        if not generation:
            return jsonify({'error': 'Generation not found'}), 404
        
        project_path = generation['project_path']
        
        if not project_path or not os.path.exists(project_path):
            return jsonify({'error': 'Project files not found. Try generating again.'}), 404
        
        # Check if build already in progress
        if generation_id in build_progress and not build_progress[generation_id].get('completed'):
            return jsonify({
                'status': 'processing',
                'message': 'Build already in progress',
                'percentage': build_progress[generation_id].get('percentage')
            })

        # Start build thread
        print(f"🚀 Starting background build for: {generation['project_name']} (ID: {generation_id})")
        
        build_progress[generation_id] = {
            'percentage': 0,
            'status': 'Starting...',
            'completed': False
        }
        
        thread = threading.Thread(target=build_worker, args=(generation_id, project_path))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'status': 'started',
            'message': 'Build started in background',
            'progress_url': f'/api/build_progress/{generation_id}'
        })
            
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Build start error: {str(e)}'
        }), 500


@app.route('/api/build_progress/<int:generation_id>')
def get_build_progress(generation_id):
    """Check build progress and status"""
    progress = build_progress.get(generation_id, {
        'percentage': 0,
        'status': 'Not started',
        'completed': False
    })
    return jsonify(progress)


@app.route('/api/build_web/<int:generation_id>', methods=['POST'])
def build_web(generation_id):
    """Build web preview for generated project"""
    try:
        generation = db.get_generation(generation_id)
        
        if not generation:
            return jsonify({'error': 'Generation not found'}), 404
        
        project_path = generation['project_path']
        
        print(f"Building web preview for: {generation['project_name']}")
        web_result = flutter_builder.build_web(project_path)
        
        if web_result['success']:
            web_path = web_result['web_path']
            db.update_web_path(generation_id, web_path)
            
            return jsonify({
                'status': 'success',
                'preview_url': f'/preview/{generation_id}/'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': web_result['error']
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/download_zip/<int:generation_id>')
def download_zip(generation_id):
    """Download project source code as ZIP"""
    try:
        generation = db.get_generation(generation_id)
        
        if not generation:
            return jsonify({'error': 'Generation not found'}), 404
        
        project_path = generation['project_path']
        
        if not os.path.exists(project_path):
            return jsonify({'error': 'Project files not found'}), 404
        
        # Create ZIP file
        zip_path = flutter_builder.create_zip(project_path)
        
        return send_file(
            zip_path,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"{generation['project_name']}.zip"
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download_apk/<int:generation_id>')
def download_apk(generation_id):
    """Download built APK file"""
    try:
        generation = db.get_generation(generation_id)
        
        if not generation:
            return jsonify({'error': 'Generation not found'}), 404
        
        apk_path = generation['apk_path']
        
        if not apk_path or not os.path.exists(apk_path):
            return jsonify({'error': 'APK not found. Build may have failed.'}), 404
        
        return send_file(
            apk_path,
            mimetype='application/vnd.android.package-archive',
            as_attachment=True,
            download_name=f"{generation['project_name']}.apk"
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/preview/<int:generation_id>/')
@app.route('/preview/<int:generation_id>/<path:filename>')
def preview(generation_id, filename='index.html'):
    """Serve Flutter web preview"""
    try:
        generation = db.get_generation(generation_id)
        
        if not generation:
            return "Generation not found", 404
        
        web_path = generation['web_path']
        
        if not web_path or not os.path.exists(web_path):
            return "Web preview not available. Build may have failed.", 404
        
        return send_from_directory(web_path, filename)
        
    except Exception as e:
        return f"Error: {str(e)}", 500


@app.route('/api/history')
def get_history():
    """Get all generations history"""
    try:
        generations = db.get_all_generations()
        return jsonify({
            'status': 'success',
            'data': generations
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/status/<int:generation_id>')
def get_status(generation_id):
    """Check build status"""
    try:
        generation = db.get_generation(generation_id)
        
        if not generation:
            return jsonify({'error': 'Generation not found'}), 404
        
        return jsonify({
            'id': generation_id,
            'project_name': generation['project_name'],
            'apk_ready': bool(generation['apk_path'] and os.path.exists(generation['apk_path'])),
            'web_ready': bool(generation['web_path'] and os.path.exists(generation['web_path'])),
            'created_at': generation['created_at']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 Prompt2Flutter - Flutter App Generator")
    print("="*70)
    print("✨ Generate complete Flutter apps from text prompts!")
    print("🤖 Powered by Ollama / DeepSeek")
    print("="*70)
    print("\n📋 Prerequisites:")
    print("  ✓ Flutter SDK installed")
    print("  ✓ Android SDK configured")
    print("  ✓ Java JDK installed")
    print("  ✓ GROQ_API_KEY environment variable set")
    print("\n🌐 Server starting on http://localhost:5002")
    print("="*70 + "\n")
    
    # Use debug mode but disable reloader to prevent interruption during long operations
    app.run(debug=True, host='0.0.0.0', port=5002, threaded=True, use_reloader=False)
