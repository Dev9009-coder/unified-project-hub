"""
Universal Database Manager
Manages database connections, stores connection details, and provides database operations
"""

import mysql.connector
from mysql.connector import Error
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import pandas as pd

class UniversalDatabaseManager:
    """
    Universal Database Manager for handling MySQL connections and operations
    """
    
    def __init__(self, config_file='database_configs.json'):
        self.config_file = config_file
        self.connections = {}
        self.active_connection = None
        self.load_configurations()
    
    def load_configurations(self) -> None:
        """Load database configurations from JSON file"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                self.connections = json.load(f)
    
    def save_configurations(self) -> None:
        """Save database configurations to JSON file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.connections, f, indent=2)
    
    def add_connection(self, connection_id: str, name: str, host: str, port: int, 
                      user: str, password: str, database: str) -> Dict[str, Any]:
        """
        Add new database connection configuration
        
        Args:
            connection_id: Unique identifier for connection
            name: Display name for connection
            host: MySQL host address
            port: MySQL port (default 3306)
            user: MySQL username
            password: MySQL password
            database: Database name
            
        Returns:
            Dict with success status and message
        """
        try:
            # Test connection first
            test_result = self.test_connection(host, port, user, password, database)
            if not test_result['success']:
                return test_result
            
            # Save connection configuration
            connection_config = {
                'id': connection_id,
                'name': name,
                'type': 'mysql',
                'host': host,
                'port': port,
                'user': user,
                'password': password,  # In production, encrypt this
                'database': database,
                'created_at': datetime.now().isoformat(),
                'active': True
            }
            
            self.connections[connection_id] = connection_config
            self.save_configurations()
            
            return {
                'success': True,
                'message': f'Database connection "{name}" added successfully',
                'connection_id': connection_id
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Failed to add connection: {str(e)}'
            }
    
    def test_connection(self, host: str, port: int, user: str, 
                       password: str, database: str) -> Dict[str, Any]:
        """
        Test database connection
        
        Returns:
            Dict with success status and message
        """
        try:
            connection = mysql.connector.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            
            if connection.is_connected():
                cursor = connection.cursor()
                cursor.execute("SELECT VERSION()")
                version = cursor.fetchone()[0]
                cursor.close()
                connection.close()
                
                return {
                    'success': True,
                    'message': f'Connection successful - MySQL {version}',
                    'mysql_version': version
                }
        
        except Error as e:
            return {
                'success': False,
                'message': f'Connection failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Unexpected error: {str(e)}'
            }
    
    def get_connection(self, connection_id: str = None) -> Optional[mysql.connector.MySQLConnection]:
        """
        Get database connection object
        
        Args:
            connection_id: ID of connection to use, defaults to active connection
            
        Returns:
            MySQL connection object or None
        """
        if connection_id is None:
            # Get first active connection
            for conn_id, config in self.connections.items():
                if config.get('active', False):
                    connection_id = conn_id
                    break
        
        if connection_id not in self.connections:
            return None
        
        config = self.connections[connection_id]
        
        try:
            connection = mysql.connector.connect(
                host=config['host'],
                port=config['port'],
                user=config['user'],
                password=config['password'],
                database=config['database']
            )
            return connection
            
        except Error as e:
            print(f"Database connection error: {e}")
            return None
    
    def get_tables(self, connection_id: str = None) -> List[str]:
        """
        Get list of all tables in database
        
        Returns:
            List of table names
        """
        connection = self.get_connection(connection_id)
        if not connection:
            return []
        
        try:
            cursor = connection.cursor()
            cursor.execute("SHOW TABLES")
            tables = [table[0] for table in cursor.fetchall()]
            cursor.close()
            connection.close()
            return tables
            
        except Error as e:
            print(f"Error fetching tables: {e}")
            return []
    
    def get_table_schema(self, table_name: str, connection_id: str = None) -> Dict[str, Any]:
        """
        Get table schema information
        
        Args:
            table_name: Name of the table
            connection_id: Database connection to use
            
        Returns:
            Dict with schema information
        """
        connection = self.get_connection(connection_id)
        if not connection:
            return {}
        
        try:
            cursor = connection.cursor()
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            
            schema = {}
            for col in columns:
                schema[col[0]] = {
                    'type': col[1],
                    'null': col[2] == 'YES',
                    'key': col[3],
                    'default': col[4],
                    'extra': col[5]
                }
            
            cursor.close()
            connection.close()
            return schema
            
        except Error as e:
            print(f"Error fetching schema: {e}")
            return {}
    
    def execute_query(self, query: str, connection_id: str = None) -> Dict[str, Any]:
        """
        Execute SQL query and return results
        
        Args:
            query: SQL query to execute
            connection_id: Database connection to use
            
        Returns:
            Dict with results and metadata
        """
        connection = self.get_connection(connection_id)
        if not connection:
            return {'success': False, 'message': 'No database connection available'}
        
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                results = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                
                return {
                    'success': True,
                    'data': results,
                    'columns': columns,
                    'row_count': len(results)
                }
            else:
                connection.commit()
                return {
                    'success': True,
                    'message': f'Query executed successfully. Rows affected: {cursor.rowcount}',
                    'rows_affected': cursor.rowcount
                }
                
        except Error as e:
            return {
                'success': False,
                'message': f'Query execution failed: {str(e)}'
            }
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def get_table_data(self, table_name: str, limit: int = 1000, 
                      connection_id: str = None) -> pd.DataFrame:
        """
        Get table data as pandas DataFrame
        
        Args:
            table_name: Name of the table
            limit: Maximum rows to fetch
            connection_id: Database connection to use
            
        Returns:
            Pandas DataFrame with table data
        """
        query = f"SELECT * FROM {table_name} LIMIT {limit}"
        result = self.execute_query(query, connection_id)
        
        if result['success']:
            return pd.DataFrame(result['data'])
        else:
            return pd.DataFrame()
    
    def get_database_stats(self, connection_id: str = None) -> Dict[str, Any]:
        """
        Get database statistics
        
        Returns:
            Dict with database statistics
        """
        connection = self.get_connection(connection_id)
        if not connection:
            return {}
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get table count
            cursor.execute("SELECT COUNT(*) as table_count FROM information_schema.tables WHERE table_schema = DATABASE()")
            table_count = cursor.fetchone()['table_count']
            
            # Get database size
            cursor.execute("""
                SELECT 
                    ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS database_size_mb
                FROM information_schema.tables 
                WHERE table_schema = DATABASE()
            """)
            db_size = cursor.fetchone()['database_size_mb'] or 0
            
            # Get table sizes
            cursor.execute("""
                SELECT 
                    table_name,
                    ROUND((data_length + index_length) / 1024 / 1024, 2) AS size_mb,
                    table_rows
                FROM information_schema.tables 
                WHERE table_schema = DATABASE()
                ORDER BY (data_length + index_length) DESC
                LIMIT 10
            """)
            table_sizes = cursor.fetchall()
            
            cursor.close()
            connection.close()
            
            return {
                'table_count': table_count,
                'database_size_mb': float(db_size),
                'largest_tables': table_sizes
            }
            
        except Error as e:
            print(f"Error getting database stats: {e}")
            return {}
    
    def get_connections(self) -> Dict[str, Dict]:
        """Get all saved database connections"""
        return self.connections
    
    def delete_connection(self, connection_id: str) -> Dict[str, Any]:
        """
        Delete a database connection configuration
        
        Args:
            connection_id: ID of connection to delete
            
        Returns:
            Dict with success status and message
        """
        if connection_id in self.connections:
            del self.connections[connection_id]
            self.save_configurations()
            return {
                'success': True,
                'message': 'Connection deleted successfully'
            }
        else:
            return {
                'success': False,
                'message': 'Connection not found'
            }
    
    def set_active_connection(self, connection_id: str) -> Dict[str, Any]:
        """
        Set active database connection
        
        Args:
            connection_id: ID of connection to make active
            
        Returns:
            Dict with success status and message
        """
        if connection_id in self.connections:
            # Set all connections to inactive
            for conn_id in self.connections:
                self.connections[conn_id]['active'] = False
            
            # Set specified connection as active
            self.connections[connection_id]['active'] = True
            self.active_connection = connection_id
            self.save_configurations()
            
            return {
                'success': True,
                'message': f'Connection "{self.connections[connection_id]["name"]}" is now active'
            }
        else:
            return {
                'success': False,
                'message': 'Connection not found'
            }