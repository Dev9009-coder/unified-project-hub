import os
from dotenv import load_dotenv
import sys

# Add the directory to sys.path
sys.path.append(os.path.join(os.getcwd(), 'page-ui-main'))

# Load .env from page-ui-main
load_dotenv(os.path.join(os.getcwd(), 'page-ui-main', '.env'))

print("Searching for .env in:", os.path.join(os.getcwd(), 'page-ui-main', '.env'))
print("GEMINI_API_KEY from env:", os.getenv('GEMINI_API_KEY')[:10] if os.getenv('GEMINI_API_KEY') else "None")

try:
    from gemini_client import GeminiClient
    client = GeminiClient()
    print("GeminiClient initialized successfully")
    
    models = client.list_models()
    print(f"Found {len(models)} models")
    if models:
        print(f"First model: {models[0]}")
    
    # Try a simple analysis 
    print("Testing analyze_app_idea...")
    result = client.analyze_app_idea("Simple calculator", category="Utility")
    if result['success']:
        print("Success! App Name:", result['app_name'])
    else:
        print("Failed:", result['error'])

except Exception as e:
    print("Error:", e)
    import traceback
    traceback.print_exc()
