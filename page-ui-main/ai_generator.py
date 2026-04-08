from flask import Flask, render_template, request, jsonify, send_file
from deepseek_client import DeepSeekClient
import os
from datetime import datetime
import io

app = Flask(__name__)

# DeepSeek API Key
DEEPSEEK_API_KEY = "sk-3f452323eae543579651841ffab5eec9"
deepseek_client = DeepSeekClient(DEEPSEEK_API_KEY)

@app.route('/')
def index():
    """Main page with code generator"""
    return render_template('generator.html')

@app.route('/api/generate', methods=['POST'])
def generate_code():
    """Generate code from prompt using DeepSeek API"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '').strip()
        
        if not prompt:
            return jsonify({
                'success': False,
                'error': 'Please enter a prompt'
            }), 400
        
        # Generate code using DeepSeek
        result = deepseek_client.generate_code(prompt)
        
        if result['success']:
            return jsonify({
                'success': True,
                'code': result['code'],
                'message': 'Code generated successfully!'
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Failed to generate code')
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/download', methods=['POST'])
def download_code():
    """Download generated code as HTML file"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        filename = data.get('filename', 'generated-code.html')
        
        if not code:
            return jsonify({
                'success': False,
                'error': 'No code to download'
            }), 400
        
        # Create a file-like object
        file_obj = io.BytesIO(code.encode('utf-8'))
        file_obj.seek(0)
        
        return send_file(
            file_obj,
            mimetype='text/html',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Download error: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 AI Code Generator with DeepSeek API")
    print("="*60)
    print("Server starting...")
    print("Open your browser and navigate to: http://localhost:5001")
    print("Press CTRL+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5001)
