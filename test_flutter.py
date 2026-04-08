
import os
import sys
from flask import Flask

base_dir = r"d:\major"
folder_path = "page-ui-main"
file_name = "prompt2flutter_app.py"

path = os.path.join(base_dir, folder_path, file_name)
import importlib.util

print(f"Testing loading {path}...")
spec = importlib.util.spec_from_file_location("flutter", path)
module = importlib.util.module_from_spec(spec)
sys.path.insert(0, os.path.join(base_dir, folder_path))
try:
    spec.loader.exec_module(module)
    print("✓ Module loaded successfully")
    app = module.app
    
    # Try to simulate a request to '/'
    with app.test_client() as client:
        print("Testing route '/'...")
        response = client.get('/')
        print(f"Status: {response.status_code}")
        if response.status_code == 500:
            print("ERROR: Root route returned 500!")
            # Try to get more info if possible
except Exception as e:
    print(f"FAILED to load or run: {e}")
    import traceback
    traceback.print_exc()
finally:
    sys.path.pop(0)
