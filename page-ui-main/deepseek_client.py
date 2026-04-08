"""
DeepSeek API Client for Code Generation
"""
import requests
import json

class DeepSeekClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_code(self, prompt):
        """
        Generate HTML/CSS/JS code from a prompt using DeepSeek API
        
        Args:
            prompt (str): User's description of the desired website/component
            
        Returns:
            dict: Generated code with html, css, and js
        """
        system_message = """You are an expert web developer. Generate clean, modern, and responsive HTML/CSS/JavaScript code based on user prompts.

IMPORTANT RULES:
1. Return ONLY valid HTML code in a single file
2. Include CSS in <style> tags in the <head>
3. Include JavaScript in <script> tags before </body>
4. Use modern, beautiful design with good UX
5. Make it responsive and mobile-friendly
6. Use semantic HTML5
7. Add smooth animations and transitions
8. Do NOT include any explanations or markdown - ONLY the HTML code
9. The code should be complete and ready to run

Return the complete HTML file that can be directly opened in a browser."""

        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": f"Create: {prompt}"}
            ],
            "temperature": 0.7,
            "max_tokens": 4000
        }
        
        try:
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            data = response.json()
            generated_code = data['choices'][0]['message']['content']
            
            # Clean up the response - remove markdown code blocks if present
            generated_code = generated_code.strip()
            if generated_code.startswith('```html'):
                generated_code = generated_code[7:]
            elif generated_code.startswith('```'):
                generated_code = generated_code[3:]
            if generated_code.endswith('```'):
                generated_code = generated_code[:-3]
            generated_code = generated_code.strip()
            
            return {
                'success': True,
                'code': generated_code,
                'message': 'Code generated successfully!'
            }
            
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'error': 'Request timed out. Please try again.',
                'code': ''
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'API Error: {str(e)}',
                'code': ''
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {str(e)}',
                'code': ''
            }
