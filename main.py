import os
import sys
from flask import Flask, render_template, send_from_directory
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.serving import run_simple

# 1. Define base directory
base_dir = os.path.dirname(os.path.abspath(__file__))

# 2. Helper to import app from specific directory without polluting sys.path permanently
import importlib.util

def load_app(app_name, folder_path, file_name='app.py'):
    folder_abs = os.path.join(base_dir, folder_path)
    path = os.path.join(folder_abs, file_name)
    
    # Load .env if it exists in the folder
    env_path = os.path.join(folder_abs, '.env')
    if os.path.exists(env_path):
        from dotenv import load_dotenv
        load_dotenv(env_path)
        print(f"✓ Loaded .env for {app_name}")

    spec = importlib.util.spec_from_file_location(app_name, path)
    module = importlib.util.module_from_spec(spec)
    
    # Add folder to sys.path temporarily so internal imports work
    sys.path.insert(0, folder_abs)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    
    # Ensure app uses the correct root_path for templates/static
    if hasattr(module, 'app'):
        module.app.root_path = folder_abs
        return module.app
    return None

# 2. Add projects to sys.path permanently if they need it for runtime lookups (mostly Work Tracking)
sys.path.append(os.path.join(base_dir, 'InterviewMirror-main'))
sys.path.append(os.path.join(base_dir, 'page-ui-main'))
sys.path.append(os.path.join(base_dir, 'dashboard'))

# 3. Load the apps
# Load apps safely — if an app fails to load (missing deps), continue
try:
    interview_app = load_app('interview', 'InterviewMirror-main', 'app.py')
except Exception as e:
    print(f"⚠️ Could not load InterviewMirror app: {e}")
    interview_app = None

try:
    flutter_app = load_app('flutter', 'page-ui-main', 'prompt2flutter_app.py')
except Exception as e:
    print(f"⚠️ Could not load Prompt2Flutter app: {e}")
    flutter_app = None

try:
    business_app = load_app('business', 'dashboard', 'app.py')
except Exception as e:
    print(f"⚠️ Could not load Business Dashboard app: {e}")
    business_app = None

# 3. Create the Master Dashboard App
dashboard_app = Flask(__name__, template_folder='.', static_folder='.')

@dashboard_app.route('/')
def index():
    return send_from_directory('.', 'hub.html')

# 4. Combine apps using DispatcherMiddleware
# Mount points:
# /          -> Dashboard (Hub)
# /interview -> InterviewMirror
# /flutter   -> Prompt2Flutter
# /work      -> Work Tracking (removed)
# /business  -> Business Dashboard
mounts = {}
if interview_app:
    mounts['/interview'] = interview_app
if flutter_app:
    mounts['/flutter'] = flutter_app
if business_app:
    mounts['/business'] = business_app

application = DispatcherMiddleware(dashboard_app, mounts)

if __name__ == '__main__':
    print("============================================================")
    print("🚀 UNIFIED PROJECT HUB RUNNING ON PORT 5000")
    print("🔗 Dashboard: http://localhost:5000/")
    print("🔗 InterviewMirror: http://localhost:5000/interview")
    print("🔗 Prompt2Flutter: http://localhost:5000/flutter")
    print("🔗 Business Dashboard: http://localhost:5000/business")
    print("============================================================")
    
    # Run using werkzeug serving (allows middleware)
    # Reloader is disabled to prevent auto-restarts during Flutter project creation
    run_simple('0.0.0.0', 5000, application, use_reloader=False, use_debugger=True, threaded=True)
