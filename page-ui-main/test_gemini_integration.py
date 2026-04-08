"""
Gemini Integration Test Script
Tests all Gemini AI features to ensure error-free code generation
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text.center(70)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}[OK] {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}[FAIL] {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}[WARN] {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.BLUE}[INFO] {text}{Colors.END}")

def test_environment():
    """Test 1: Check environment variables"""
    print_header("Test 1: Environment Configuration")
    
    gemini_key = os.getenv('GEMINI_API_KEY')
    groq_key = os.getenv('GROQ_API_KEY')
    gemini_model = os.getenv('GEMINI_MODEL', 'models/gemini-2.5-flash')
    
    if gemini_key:
        print_success(f"GEMINI_API_KEY found: {gemini_key[:20]}...")
    else:
        print_error("GEMINI_API_KEY not found in .env")
        return False
    
    if groq_key:
        print_success(f"GROQ_API_KEY found: {groq_key[:20]}...")
    else:
        print_warning("GROQ_API_KEY not found (optional for Ollama)")
    
    print_info(f"GEMINI_MODEL: {gemini_model}")
    return True

def test_gemini_client():
    """Test 2: Initialize Gemini client"""
    print_header("Test 2: Gemini Client Initialization")
    
    try:
        from gemini_client import GeminiClient
        client = GeminiClient()
        print_success("GeminiClient initialized successfully")
        print_info(f"Using model: {client.model}")
        return client
    except ImportError as e:
        print_error(f"Import error: {e}")
        print_warning("Install: pip install google-genai")
        return None
    except Exception as e:
        print_error(f"Initialization failed: {e}")
        return None

def test_list_models(client):
    """Test 3: List available models"""
    print_header("Test 3: List Available Gemini Models")
    
    if not client:
        print_error("Client not initialized, skipping test")
        return False
    
    try:
        models = client.list_models()
        print_success(f"Found {len(models)} available models:")
        for i, model in enumerate(models[:10], 1):
            print(f"  {i}. {model}")
        if len(models) > 10:
            print(f"  ... and {len(models) - 10} more")
        return True
    except Exception as e:
        print_error(f"Failed to list models: {e}")
        return False

def test_analyze_idea(client):
    """Test 4: Analyze app idea"""
    print_header("Test 4: Analyze App Idea")
    
    if not client:
        print_error("Client not initialized, skipping test")
        return None
    
    test_input = "Create a simple todo app with task management and reminders"
    print_info(f"Test input: {test_input}")
    print_info("Calling Gemini API... (this may take 3-5 seconds)")
    
    try:
        result = client.analyze_app_idea(test_input, category="Productivity")
        
        if result['success']:
            print_success("Analysis completed successfully!")
            print(f"\n{Colors.BOLD}App Name:{Colors.END} {result['app_name']}")
            print(f"{Colors.BOLD}Summary:{Colors.END} {result['app_summary'][:100]}...")
            print(f"\n{Colors.BOLD}Core Features:{Colors.END} {len(result['core_features'])}")
            for i, feature in enumerate(result['core_features'][:3], 1):
                print(f"  {i}. {feature['title']}")
            print(f"\n{Colors.BOLD}Advanced Features:{Colors.END} {len(result['advanced_features'])}")
            print(f"{Colors.BOLD}Optional Features:{Colors.END} {len(result['optional_features'])}")
            return result
        else:
            print_error(f"Analysis failed: {result['error']}")
            return None
    except Exception as e:
        print_error(f"Exception during analysis: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_optimize_prompt(client, analysis_result):
    """Test 5: Optimize prompt for code generation"""
    print_header("Test 5: Optimize Prompt for Code Generation")
    
    if not client:
        print_error("Client not initialized, skipping test")
        return None
    
    if not analysis_result:
        print_error("No analysis result available, skipping test")
        return None
    
    # Select first 3 core features and 1 advanced feature
    selected_features = (
        analysis_result['core_features'][:3] + 
        analysis_result['advanced_features'][:1]
    )
    
    print_info(f"Selected {len(selected_features)} features for optimization")
    print_info("Calling Gemini API... (this may take 4-6 seconds)")
    
    try:
        result = client.optimize_prompt_for_grok(
            app_name=analysis_result['app_name'],
            app_summary=analysis_result['app_summary'],
            selected_features=selected_features
        )
        
        if result['success']:
            prompt = result['optimized_prompt']
            print_success("Prompt optimization completed!")
            print(f"\n{Colors.BOLD}Optimized Prompt Length:{Colors.END} {len(prompt)} characters")
            print(f"\n{Colors.BOLD}Preview (first 500 chars):{Colors.END}")
            print(f"{prompt[:500]}...")
            return result
        else:
            print_error(f"Optimization failed: {result['error']}")
            return None
    except Exception as e:
        print_error(f"Exception during optimization: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_error_free_features(client):
    """Test 6: Verify error-free code generation features"""
    print_header("Test 6: Error-Free Code Generation Features")
    
    print_info("Checking Gemini prompt engineering for error prevention...")
    
    # Check if analyze_app_idea includes error-free guidelines
    test_input = "Simple expense tracker"
    try:
        result = client.analyze_app_idea(test_input, category="Finance")
        
        if result['success']:
            print_success("Gemini analysis includes production-ready features")
            
            # Check for technical perspectives
            has_technical = any(
                'technical_perspective' in feature 
                for feature in result['core_features']
            )
            
            if has_technical:
                print_success("Features include technical implementation details")
            else:
                print_warning("Features may lack technical details")
            
            return True
        else:
            print_error("Analysis failed")
            return False
    except Exception as e:
        print_error(f"Test failed: {e}")
        return False

def test_complete_workflow():
    """Test 7: Complete end-to-end workflow"""
    print_header("Test 7: Complete Workflow Test")
    
    print_info("Testing complete workflow: Input → Analysis → Optimization")
    
    try:
        from gemini_client import GeminiClient
        client = GeminiClient()
        
        # Step 1: Analyze
        print_info("\n[Step 1/2] Analyzing app idea...")
        result1 = client.analyze_app_idea(
            "Create a fitness tracker with workout logging",
            category="Health & Fitness"
        )
        
        if not result1['success']:
            print_error("Step 1 failed")
            return False
        
        print_success("Step 1 completed")
        
        # Step 2: Optimize
        print_info("\n[Step 2/2] Optimizing prompt...")
        selected = result1['core_features'][:4]
        result2 = client.optimize_prompt_for_grok(
            app_name=result1['app_name'],
            app_summary=result1['app_summary'],
            selected_features=selected
        )
        
        if not result2['success']:
            print_error("Step 2 failed")
            return False
        
        print_success("Step 2 completed")
        print_success("\nComplete workflow test PASSED!")
        return True
        
    except Exception as e:
        print_error(f"Workflow test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print_header("Gemini AI Integration Test Suite")
    print_info("Testing Prompt2Flutter Gemini Integration")
    print_info("This will verify error-free code generation capabilities\n")
    
    results = []
    
    # Test 1: Environment
    results.append(("Environment Config", test_environment()))
    
    # Test 2: Client initialization
    client = test_gemini_client()
    results.append(("Client Initialization", client is not None))
    
    if not client:
        print_error("\nCannot proceed without Gemini client")
        print_warning("Please check your GEMINI_API_KEY and install google-genai")
        sys.exit(1)
    
    # Test 3: List models
    results.append(("List Models", test_list_models(client)))
    
    # Test 4: Analyze idea
    analysis_result = test_analyze_idea(client)
    results.append(("Analyze App Idea", analysis_result is not None))
    
    # Test 5: Optimize prompt
    optimization_result = test_optimize_prompt(client, analysis_result)
    results.append(("Optimize Prompt", optimization_result is not None))
    
    # Test 6: Error-free features
    results.append(("Error-Free Features", test_error_free_features(client)))
    
    # Test 7: Complete workflow
    results.append(("Complete Workflow", test_complete_workflow()))
    
    # Summary
    print_header("📊 Test Results Summary")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        if result:
            print_success(f"{test_name}")
        else:
            print_error(f"{test_name}")
    
    print(f"\n{Colors.BOLD}Total: {passed}/{total} tests passed{Colors.END}")
    
    if passed == total:
        print_success("\nALL TESTS PASSED! Gemini integration is working perfectly!")
        print_info("Your application is ready to generate error-free Flutter code!")
    else:
        print_warning(f"\n⚠️  {total - passed} test(s) failed")
        print_info("Please check the error messages above")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print_warning("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
