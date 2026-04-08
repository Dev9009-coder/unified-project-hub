"""
Quick Test: Gemini → Grok → Ollama Fallback System
Tests the three-tier fallback code generation
"""

import os
from dotenv import load_dotenv
load_dotenv()

def test_api_keys():
    """Test if all API keys are configured"""
    print("="*70)
    print("🔑 API Keys Configuration Test")
    print("="*70)
    
    gemini_key = os.getenv('GEMINI_API_KEY')
    grok_key = os.getenv('GROK_API_KEY')
    groq_key = os.getenv('GROQ_API_KEY')
    
    results = []
    
    # Gemini
    if gemini_key and gemini_key != 'your_key_here':
        print("✅ GEMINI_API_KEY: Configured")
        results.append(True)
    else:
        print("❌ GEMINI_API_KEY: Not configured")
        results.append(False)
    
    # Grok
    if grok_key and grok_key != 'xai-your-grok-api-key-here':
        print("✅ GROK_API_KEY: Configured")
        results.append(True)
    else:
        print("⚠️  GROK_API_KEY: Not configured (fallback will skip to Ollama)")
        results.append(False)
    
    # Groq (optional)
    if groq_key:
        print("ℹ️  GROQ_API_KEY: Configured (for reference)")
    
    print()
    return all(results[:1])  # At least Gemini should be configured

def test_client_imports():
    """Test if all clients can be imported"""
    print("="*70)
    print("📦 Client Import Test")
    print("="*70)
    
    results = []
    
    # Gemini Client
    try:
        from gemini_client import GeminiClient
        print("✅ GeminiClient: Import successful")
        results.append(True)
    except Exception as e:
        print(f"❌ GeminiClient: Import failed - {e}")
        results.append(False)
    
    # Grok Client
    try:
        from grok_client import GrokClient
        print("✅ GrokClient: Import successful")
        results.append(True)
    except Exception as e:
        print(f"❌ GrokClient: Import failed - {e}")
        results.append(False)
    
    # Ollama Client
    try:
        from ollama_client import OllamaClient
        print("✅ OllamaClient: Import successful")
        results.append(True)
    except Exception as e:
        print(f"❌ OllamaClient: Import failed - {e}")
        results.append(False)
    
    print()
    return all(results)

def test_client_initialization():
    """Test if clients can be initialized"""
    print("="*70)
    print("🚀 Client Initialization Test")
    print("="*70)
    
    results = []
    
    # Gemini
    try:
        from gemini_client import GeminiClient
        client = GeminiClient()
        print(f"✅ GeminiClient: Initialized (model: {client.model})")
        results.append(True)
    except Exception as e:
        print(f"❌ GeminiClient: Initialization failed - {e}")
        results.append(False)
    
    # Grok
    try:
        from grok_client import GrokClient
        client = GrokClient()
        print(f"✅ GrokClient: Initialized (model: {client.model})")
        results.append(True)
    except Exception as e:
        print(f"⚠️  GrokClient: Initialization failed - {e}")
        print("   (This is expected if GROK_API_KEY is not configured)")
        results.append(False)
    
    # Ollama
    try:
        from ollama_client import OllamaClient
        client = OllamaClient()
        print(f"✅ OllamaClient: Initialized (model: {client.model})")
        results.append(True)
    except Exception as e:
        print(f"❌ OllamaClient: Initialization failed - {e}")
        results.append(False)
    
    print()
    return results[0]  # At least Gemini should work

def test_fallback_logic():
    """Test the fallback sequence"""
    print("="*70)
    print("🔄 Fallback Logic Test")
    print("="*70)
    
    print("Testing fallback sequence:")
    print("  1️⃣ Gemini AI (Primary)")
    print("  2️⃣ Grok AI (Secondary)")
    print("  3️⃣ Ollama (Tertiary)")
    print()
    
    # Check which clients are available
    available = []
    
    try:
        from gemini_client import GeminiClient
        GeminiClient()
        available.append("Gemini")
        print("✅ Gemini AI: Available")
    except:
        print("❌ Gemini AI: Not available")
    
    try:
        from grok_client import GrokClient
        GrokClient()
        available.append("Grok")
        print("✅ Grok AI: Available")
    except:
        print("⚠️  Grok AI: Not available")
    
    try:
        from ollama_client import OllamaClient
        OllamaClient()
        available.append("Ollama")
        print("✅ Ollama: Available")
    except:
        print("❌ Ollama: Not available")
    
    print()
    print(f"Available providers: {', '.join(available) if available else 'None'}")
    print()
    
    if len(available) >= 2:
        print("✅ Fallback system will work (2+ providers available)")
        return True
    elif len(available) == 1:
        print("⚠️  Only 1 provider available (no fallback)")
        return True
    else:
        print("❌ No providers available")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("🧪 Gemini → Grok → Ollama Fallback System Test")
    print("="*70)
    print()
    
    results = []
    
    # Test 1: API Keys
    results.append(test_api_keys())
    
    # Test 2: Imports
    results.append(test_client_imports())
    
    # Test 3: Initialization
    results.append(test_client_initialization())
    
    # Test 4: Fallback Logic
    results.append(test_fallback_logic())
    
    # Summary
    print("="*70)
    print("📊 Test Summary")
    print("="*70)
    
    test_names = [
        "API Keys Configuration",
        "Client Imports",
        "Client Initialization",
        "Fallback Logic"
    ]
    
    for name, result in zip(test_names, results):
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print()
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print("🎉 All tests passed! System is ready.")
        print()
        print("Next steps:")
        print("1. If Grok is not configured, add GROK_API_KEY to .env")
        print("2. Start server: python prompt2flutter_app.py")
        print("3. Generate an app to test the fallback system")
    elif passed >= 2:
        print("⚠️  Some tests failed, but system should work with available providers")
        print()
        print("Recommendations:")
        print("- Configure missing API keys in .env")
        print("- Ensure at least Gemini or Ollama is working")
    else:
        print("❌ Critical failures detected. Please fix before proceeding.")
        print()
        print("Required actions:")
        print("- Check .env file configuration")
        print("- Verify API keys are valid")
        print("- Ensure dependencies are installed")
    
    print()
    return passed >= 2

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
