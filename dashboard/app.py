from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from werkzeug.utils import secure_filename
import json
import os
from datetime import datetime
import pandas as pd
from ai_analyzer import AIDataAnalyzer

app = Flask(__name__)
CORS(app)

# AI Analyzer instance
ai_analyzer = AIDataAnalyzer()

@app.before_request
def setup_folders():
    if not hasattr(app, '_folders_setup'):
        upload_path = os.path.join(app.root_path, 'uploads')
        os.makedirs(upload_path, exist_ok=True)
        app.config['UPLOAD_FOLDER'] = upload_path
        app._folders_setup = True

# Data storage file
def get_data_file_path():
    return os.path.join(app.root_path, 'data_storage.json')

def load_data():
    """Load data from JSON file"""
    data_file = get_data_file_path()
    if os.path.exists(data_file):
        with open(data_file, 'r') as f:
            return json.load(f)
    return {"tables": {}, "schemas": {}}

def save_data(data):
    """Save data to JSON file"""
    data_file = get_data_file_path()
    with open(data_file, 'w') as f:
        json.dump(data, f, indent=2, default=str)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/tables', methods=['GET'])
def get_tables():
    """Get all table names"""
    data = load_data()
    return jsonify(list(data['tables'].keys()))

@app.route('/api/table/<table_name>', methods=['GET'])
def get_table_data(table_name):
    """Get data for a specific table"""
    data = load_data()
    if table_name in data['tables']:
        return jsonify({
            'schema': data['schemas'].get(table_name, {}),
            'data': data['tables'][table_name]
        })
    return jsonify({'error': 'Table not found'}), 404

@app.route('/api/table/<table_name>', methods=['POST'])
def create_table(table_name):
    """Create a new table with schema"""
    data = load_data()
    schema = request.json.get('schema', {})
    
    data['tables'][table_name] = []
    data['schemas'][table_name] = schema
    
    save_data(data)
    return jsonify({'message': 'Table created successfully'})

@app.route('/api/table/<table_name>/records', methods=['POST'])
def add_record(table_name):
    """Add a new record to table"""
    data = load_data()
    
    if table_name not in data['tables']:
        return jsonify({'error': 'Table not found'}), 404
    
    record = request.json
    record['_id'] = len(data['tables'][table_name]) + 1
    record['_created_at'] = datetime.now().isoformat()
    
    data['tables'][table_name].append(record)
    save_data(data)
    
    return jsonify({'message': 'Record added successfully', 'record': record})

@app.route('/api/table/<table_name>/records/<int:record_id>', methods=['PUT'])
def update_record(table_name, record_id):
    """Update an existing record"""
    data = load_data()
    
    if table_name not in data['tables']:
        return jsonify({'error': 'Table not found'}), 404
    
    records = data['tables'][table_name]
    for i, record in enumerate(records):
        if record.get('_id') == record_id:
            update_data = request.json
            update_data['_id'] = record_id
            update_data['_updated_at'] = datetime.now().isoformat()
            records[i] = update_data
            save_data(data)
            return jsonify({'message': 'Record updated successfully'})
    
    return jsonify({'error': 'Record not found'}), 404

@app.route('/api/table/<table_name>/records/<int:record_id>', methods=['DELETE'])
def delete_record(table_name, record_id):
    """Delete a record"""
    data = load_data()
    
    if table_name not in data['tables']:
        return jsonify({'error': 'Table not found'}), 404
    
    records = data['tables'][table_name]
    for i, record in enumerate(records):
        if record.get('_id') == record_id:
            records.pop(i)
            save_data(data)
            return jsonify({'message': 'Record deleted successfully'})
    
    return jsonify({'error': 'Record not found'}), 404

@app.route('/api/table/<table_name>/export', methods=['GET'])
def export_table(table_name):
    """Export table data as CSV"""
    data = load_data()
    
    if table_name not in data['tables']:
        return jsonify({'error': 'Table not found'}), 404
    
    df = pd.DataFrame(data['tables'][table_name])
    csv_data = df.to_csv(index=False)
    
    return jsonify({'csv_data': csv_data})

@app.route('/api/analytics/<table_name>', methods=['GET'])
def get_analytics(table_name):
    """Get basic analytics for a table"""
    data = load_data()
    
    if table_name not in data['tables']:
        return jsonify({'error': 'Table not found'}), 404
    
    records = data['tables'][table_name]
    if not records:
        return jsonify({'analytics': {}})
    
    df = pd.DataFrame(records)
    analytics = {
        'total_records': len(records),
        'numeric_stats': {},
        'categorical_stats': {}
    }
    
    # Analyze numeric columns
    numeric_cols = df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        analytics['numeric_stats'][col] = {
            'mean': float(df[col].mean()) if pd.notna(df[col].mean()) else 0,
            'sum': float(df[col].sum()) if pd.notna(df[col].sum()) else 0,
            'min': float(df[col].min()) if pd.notna(df[col].min()) else 0,
            'max': float(df[col].max()) if pd.notna(df[col].max()) else 0,
            'count': int(df[col].count())
        }
    
    # Analyze categorical columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        if col not in ['_id', '_created_at', '_updated_at']:
            value_counts = df[col].value_counts().to_dict()
            # Convert numpy types to Python native types
            analytics['categorical_stats'][col] = {str(k): int(v) for k, v in value_counts.items()}
    
    return jsonify({'analytics': analytics})

if __name__ == '__main__':
    app.run(debug=True, port=5000)