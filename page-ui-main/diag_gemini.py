import os
import traceback
from dotenv import load_dotenv
from gemini_client import GeminiClient

load_dotenv()

try:
    print("Testing GeminiClient initialization...")
    client = GeminiClient()
    print(f"Client initialized. Model: {client.model}")
    
    print("\nTesting list_models()...")
    models = client.list_models()
    print(f"Success! Found {len(models)} models.")
    for m in models[:5]:
        print(f" - {m}")
        
except Exception as e:
    print("\nERROR CAUGHT:")
    print(str(e))
    traceback.print_exc()
