"""
Universal Data Manager - AI-Powered Dashboard Application
Automatically connects to MySQL databases and generates intelligent dashboards
"""

from flask import Flask, render_template, jsonify, request, session
from flask_cors import CORS
from werkzeug.utils import secure_filename
import json
import os
from datetime import datetime
import pandas as pd
from database_manager import UniversalDatabaseManager
from enhanced_ai_analyzer import UniversalAIAnalyzer

app = Flask(__name__)
CORS(app)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Configuration
UPLOAD_FOLDER = 'uploads' 
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload

# Create upload folder if not exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize managers
db_manager = UniversalDatabaseManager()
ai_analyzer = UniversalAIAnalyzer(db_manager)

# Data storage file for non-database data
DATA_FILE = 'data_storage.json'

def load_data():
    """Load data from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {"tables": {}, "schemas": {}, "dashboards": {}}

def save_data(data):
    """Save data to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2, default=str)

# ============================================================================
# DATABASE CONNECTION ROUTES
# ============================================================================

@app.route('/api/database/connections', methods=['GET'])
def get_database_connections():
    """Get all database connections"""
    connections = db_manager.get_connections()
    return jsonify(connections)

@app.route('/api/database/connections', methods=['POST'])
def add_database_connection():
    """Add new database connection"""
    data = request.json
    
    result = db_manager.add_connection(
        connection_id=data['id'],
        name=data['name'],
        host=data['host'],
        port=int(data.get('port', 3306)),
        user=data['user'],
        password=data['password'],
        database=data['database']
    )
    
    return jsonify(result)

@app.route('/api/database/connections/<connection_id>', methods=['DELETE'])
def delete_database_connection(connection_id):
    """Delete database connection"""
    result = db_manager.delete_connection(connection_id)
    return jsonify(result)

@app.route('/api/database/connections/<connection_id>/activate', methods=['POST'])
def activate_database_connection(connection_id):
    """Set active database connection"""
    result = db_manager.set_active_connection(connection_id)
    return jsonify(result)

@app.route('/api/database/test', methods=['POST'])
def test_database_connection():
    """Test database connection"""
    data = request.json
    
    result = db_manager.test_connection(
        host=data['host'],
        port=int(data.get('port', 3306)),
        user=data['user'],
        password=data['password'],
        database=data['database']
    )
    
    return jsonify(result)

# ============================================================================
# DATABASE OPERATIONS ROUTES
# ============================================================================

@app.route('/api/database/tables', methods=['GET'])
def get_database_tables():
    """Get tables from active database"""
    connection_id = request.args.get('connection_id')
    tables = db_manager.get_tables(connection_id)
    return jsonify(tables)

@app.route('/api/database/tables/<table_name>/schema', methods=['GET'])
def get_table_schema(table_name):
    """Get table schema"""
    connection_id = request.args.get('connection_id')
    schema = db_manager.get_table_schema(table_name, connection_id)
    return jsonify(schema)

@app.route('/api/database/tables/<table_name>/data', methods=['GET'])
def get_table_data(table_name):
    """Get table data"""
    connection_id = request.args.get('connection_id')
    limit = int(request.args.get('limit', 1000))
    
    df = db_manager.get_table_data(table_name, limit, connection_id)
    
    if not df.empty:
        return jsonify({
            'success': True,
            'data': df.to_dict('records'),
            'columns': df.columns.tolist(),
            'total_rows': len(df)
        })
    else:
        return jsonify({
            'success': False,
            'message': 'No data found'
        })

@app.route('/api/database/query', methods=['POST'])
def execute_database_query():
    """Execute SQL query"""
    data = request.json
    connection_id = data.get('connection_id')
    query = data.get('query')
    
    if not query:
        return jsonify({'success': False, 'message': 'Query is required'})
    
    result = db_manager.execute_query(query, connection_id)
    return jsonify(result)

@app.route('/api/database/stats', methods=['GET'])
def get_database_stats():
    """Get database statistics"""
    connection_id = request.args.get('connection_id')
    stats = db_manager.get_database_stats(connection_id)
    return jsonify(stats)

# ============================================================================
# AI ANALYSIS ROUTES  
# ============================================================================

@app.route('/api/ai/analyze/table/<table_name>', methods=['POST'])
def analyze_table():
    """AI analysis of specific table"""
    data = request.json
    connection_id = data.get('connection_id')
    table_name = data.get('table_name')
    
    try:
        analysis = ai_analyzer.analyze_table(table_name, connection_id)
        return jsonify({
            'success': True,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Analysis failed: {str(e)}'
        })

@app.route('/api/ai/analyze/database', methods=['POST'])
def analyze_database():
    """AI analysis of entire database"""
    data = request.json
    connection_id = data.get('connection_id')
    
    try:
        analysis = ai_analyzer.analyze_entire_database(connection_id)
        return jsonify({
            'success': True,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Database analysis failed: {str(e)}'
        })

@app.route('/api/ai/dashboards/generate', methods=['POST'])
def generate_auto_dashboards():
    """Generate automatic dashboards"""
    data = request.json
    connection_id = data.get('connection_id')
    table_name = data.get('table_name')  # Optional - if not provided, analyzes entire database
    
    try:
        dashboards = ai_analyzer.generate_auto_dashboards(table_name, connection_id)
        
        # Store generated dashboards
        stored_data = load_data()
        dashboard_key = f"{connection_id}_{table_name}" if table_name else connection_id
        stored_data['dashboards'][dashboard_key] = {
            'dashboards': dashboards,
            'generated_at': datetime.now().isoformat(),
            'connection_id': connection_id,
            'table_name': table_name
        }
        save_data(stored_data)
        
        return jsonify({
            'success': True,
            'dashboards': dashboards,
            'dashboard_count': len(dashboards)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Dashboard generation failed: {str(e)}'
        })

@app.route('/api/dashboards', methods=['GET'])
def get_dashboards():
    """Get all generated dashboards"""
    stored_data = load_data()
    dashboards = stored_data.get('dashboards', {})
    return jsonify(dashboards)

@app.route('/api/dashboards/<dashboard_key>', methods=['GET'])
def get_dashboard(dashboard_key):
    """Get specific dashboard"""
    stored_data = load_data()
    dashboards = stored_data.get('dashboards', {})
    
    if dashboard_key in dashboards:
        return jsonify(dashboards[dashboard_key])
    else:
        return jsonify({'error': 'Dashboard not found'}), 404

@app.route('/api/charts/<chart_id>/data', methods=['POST'])
def get_chart_data(chart_id):
    """Get data for specific chart"""
    data = request.json
    connection_id = data.get('connection_id')
    table_name = data.get('table_name')
    chart_config = data.get('chart_config')
    
    try:
        # Reload data and analysis
        ai_analyzer.analyze_table(table_name, connection_id)
        chart_data = ai_analyzer.get_chart_data(chart_config)
        
        return jsonify({
            'success': True,
            'data': chart_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to get chart data: {str(e)}'
        })

# ============================================================================
# BUSINESS INTELLIGENCE ROUTES
# ============================================================================

@app.route('/api/insights/<table_name>', methods=['GET'])
def get_business_insights(table_name):
    """Get AI-generated business insights for table"""
    connection_id = request.args.get('connection_id')
    
    try:
        # Analyze table to get insights
        analysis = ai_analyzer.analyze_table(table_name, connection_id)
        insights = analysis.get('business_insights', [])
        
        return jsonify({
            'success': True,
            'insights': insights
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to generate insights: {str(e)}'
        })

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    """Get AI recommendations based on data analysis"""
    connection_id = request.args.get('connection_id')
    
    try:
        # Get database stats and generate recommendations
        stats = db_manager.get_database_stats(connection_id)
        recommendations = []
        
        # Generate recommendations based on database stats
        if stats.get('database_size_mb', 0) > 1000:  # > 1GB
            recommendations.append({
                'type': 'performance',
                'title': 'Large Database Optimization',
                'description': 'Consider implementing database indexing and query optimization',
                'priority': 'high'
            })
        
        if stats.get('table_count', 0) > 50:
            recommendations.append({
                'type': 'organization',
                'title': 'Database Structure Review',
                'description': 'Review database schema for potential normalization opportunities',
                'priority': 'medium'
            })
        
        return jsonify({
            'success': True,
            'recommendations': recommendations
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to generate recommendations: {str(e)}'
        })

# ============================================================================
# LEGACY ROUTES (for backward compatibility)
# ============================================================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/tables', methods=['GET'])
def get_tables():
    """Get all table names (legacy support)"""
    # First try database tables
    db_tables = db_manager.get_tables()
    
    # Then add stored tables
    data = load_data()
    stored_tables = list(data['tables'].keys())
    
    all_tables = db_tables + stored_tables
    return jsonify(list(set(all_tables)))  # Remove duplicates

@app.route('/api/table/<table_name>', methods=['GET'])
def get_table_data_legacy(table_name):
    """Get data for a specific table (legacy support)"""
    # First try database
    df = db_manager.get_table_data(table_name, limit=1000)
    
    if not df.empty:
        schema = db_manager.get_table_schema(table_name)
        return jsonify({
            'schema': schema,
            'data': df.to_dict('records')
        })
    
    # Fall back to stored data
    data = load_data()
    if table_name in data['tables']:
        return jsonify({
            'schema': data['schemas'].get(table_name, {}),
            'data': data['tables'][table_name]
        })
    
    return jsonify({'error': 'Table not found'}), 404

@app.route('/api/analytics/<table_name>', methods=['GET'])
def get_analytics_legacy(table_name):
    """Get analytics for a table (legacy support)"""
    try:
        # Try AI analysis first
        analysis = ai_analyzer.analyze_table(table_name)
        
        if analysis and not analysis.get('error'):
            # Convert AI analysis to legacy format
            analytics = {
                'total_records': analysis.get('table_info', {}).get('row_count', 0),
                'numeric_stats': {},
                'categorical_stats': {}
            }
            
            # Convert metrics
            metrics = analysis.get('metrics', {})
            for col, values in metrics.items():
                analytics['numeric_stats'][col] = {
                    'mean': values.get('mean', 0),
                    'sum': values.get('sum', 0),
                    'min': values.get('min', 0),
                    'max': values.get('max', 0),
                    'count': values.get('count', 0)
                }
            
            # Convert categories
            categories = analysis.get('categories', {})
            for col, cat_data in categories.items():
                analytics['categorical_stats'][col] = cat_data.get('distribution', {})
            
            return jsonify({'analytics': analytics})
        
    except Exception as e:
        print(f"AI analysis failed: {e}")
    
    # Fall back to legacy analytics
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
            analytics['categorical_stats'][col] = {str(k): int(v) for k, v in value_counts.items()}
    
    return jsonify({'analytics': analytics})

# ============================================================================
# MAIN APPLICATION
# ============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("Universal Data Manager - AI-Powered Dashboard")
    print("=" * 60)
    print("Features:")
    print("• Connect to any MySQL database")
    print("• Automatic dashboard generation") 
    print("• AI-powered data analysis")
    print("• Business insights and recommendations")
    print("• Data quality assessment")
    print("=" * 60)
    print("Server starting on http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, port=5000, host='0.0.0.0')