"""
Database module for Prompt2Flutter
Stores generation metadata in SQLite
"""

import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager


class Database:
    def __init__(self, db_path='prompt2flutter.db'):
        """Initialize database connection"""
        self.db_path = db_path
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def init_database(self):
        """Create database tables if they don't exist"""
        with self.get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS generations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt TEXT NOT NULL,
                    category TEXT NOT NULL,
                    project_name TEXT NOT NULL,
                    project_path TEXT,
                    files_json TEXT NOT NULL,
                    apk_path TEXT,
                    web_path TEXT,
                    created_at TEXT NOT NULL
                )
            ''')
        
        print("✓ Database initialized")
    
    def create_generation(self, prompt, category, project_name, files_json):
        """
        Create a new generation record
        
        Returns:
            int: Generation ID
        """
        with self.get_connection() as conn:
            cursor = conn.execute('''
                INSERT INTO generations (
                    prompt, category, project_name, files_json, created_at
                ) VALUES (?, ?, ?, ?, ?)
            ''', (
                prompt,
                category,
                project_name,
                files_json,
                datetime.now().isoformat()
            ))
            
            return cursor.lastrowid
    
    def get_generation(self, generation_id):
        """
        Get generation by ID
        
        Returns:
            dict or None
        """
        with self.get_connection() as conn:
            cursor = conn.execute('''
                SELECT * FROM generations WHERE id = ?
            ''', (generation_id,))
            
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
    
    def get_all_generations(self, limit=50):
        """
        Get all generations, ordered by most recent
        
        Returns:
            list of dicts
        """
        with self.get_connection() as conn:
            cursor = conn.execute('''
                SELECT id, prompt, category, project_name, created_at,
                       apk_path, web_path
                FROM generations
                ORDER BY id DESC
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def update_generation_files(self, generation_id, project_name, files_json):
        """Update project name and files after generation"""
        with self.get_connection() as conn:
            conn.execute('''
                UPDATE generations
                SET project_name = ?, files_json = ?
                WHERE id = ?
            ''', (project_name, files_json, generation_id))

    def update_project_path(self, generation_id, project_path):
        """Update project path"""
        with self.get_connection() as conn:
            conn.execute('''
                UPDATE generations
                SET project_path = ?
                WHERE id = ?
            ''', (project_path, generation_id))
    
    def update_apk_path(self, generation_id, apk_path):
        """Update APK path"""
        with self.get_connection() as conn:
            conn.execute('''
                UPDATE generations
                SET apk_path = ?
                WHERE id = ?
            ''', (apk_path, generation_id))
    
    def update_web_path(self, generation_id, web_path):
        """Update web preview path"""
        with self.get_connection() as conn:
            conn.execute('''
                UPDATE generations
                SET web_path = ?
                WHERE id = ?
            ''', (web_path, generation_id))
    
    def delete_generation(self, generation_id):
        """Delete a generation record"""
        with self.get_connection() as conn:
            conn.execute('''
                DELETE FROM generations WHERE id = ?
            ''', (generation_id,))
