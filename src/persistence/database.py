import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from utils.logger import get_logger

class Database:
    """SQLite database manager for JARVIS"""
    
    def __init__(self, db_path: str):
        self.logger = get_logger()
        self.db_path = db_path
        self.connection = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            
            cursor = self.connection.cursor()
            
            # Conversations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    context TEXT
                )
            ''')
            
            # User preferences table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tasks table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_type TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    completed_at DATETIME,
                    result TEXT,
                    requires_confirmation BOOLEAN DEFAULT 0,
                    confirmed BOOLEAN DEFAULT 0
                )
            ''')
            
            # Memory embeddings table (simplified)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS memory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE,
                    value TEXT NOT NULL,
                    category TEXT,
                    importance INTEGER DEFAULT 1,
                    last_accessed DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.connection.commit()
            self.logger.info("Database initialized successfully")
            
        except sqlite3.Error as e:
            self.logger.error(f"Database initialization error: {e}")
            raise
    
    def save_conversation(self, session_id: str, role: str, content: str, context: Optional[Dict] = None):
        """Save a conversation entry"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO conversations (session_id, role, content, context) VALUES (?, ?, ?, ?)",
                (session_id, role, content, json.dumps(context) if context else None)
            )
            self.connection.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            self.logger.error(f"Error saving conversation: {e}")
            return None
    
    def get_recent_conversations(self, session_id: str, limit: int = 50) -> List[Dict]:
        """Get recent conversations for a session"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "SELECT role, content, timestamp, context FROM conversations "
                "WHERE session_id = ? ORDER BY timestamp DESC LIMIT ?",
                (session_id, limit)
            )
            rows = cursor.fetchall()
            
            conversations = []
            for row in reversed(rows):  # Return in chronological order
                conversations.append({
                    'role': row['role'],
                    'content': row['content'],
                    'timestamp': row['timestamp'],
                    'context': json.loads(row['context']) if row['context'] else None
                })
            return conversations
        except sqlite3.Error as e:
            self.logger.error(f"Error retrieving conversations: {e}")
            return []
    
    def save_preference(self, key: str, value: Any):
        """Save or update user preference"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO preferences (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
                (key, json.dumps(value))
            )
            self.connection.commit()
        except sqlite3.Error as e:
            self.logger.error(f"Error saving preference: {e}")
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT value FROM preferences WHERE key = ?", (key,))
            row = cursor.fetchone()
            if row:
                return json.loads(row['value'])
            return default
        except sqlite3.Error as e:
            self.logger.error(f"Error retrieving preference: {e}")
            return default
    
    def save_memory(self, key: str, value: Any, category: str = 'general', importance: int = 1):
        """Save to long-term memory"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO memory (key, value, category, importance, last_accessed) "
                "VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)",
                (key, json.dumps(value), category, importance)
            )
            self.connection.commit()
        except sqlite3.Error as e:
            self.logger.error(f"Error saving memory: {e}")
    
    def get_memory(self, key: str) -> Optional[Any]:
        """Retrieve from long-term memory"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "UPDATE memory SET last_accessed = CURRENT_TIMESTAMP WHERE key = ? RETURNING value",
                (key,)
            )
            row = cursor.fetchone()
            if row:
                return json.loads(row['value'])
            return None
        except sqlite3.Error as e:
            self.logger.error(f"Error retrieving memory: {e}")
            return None
    
    def save_task(self, task_type: str, description: str, requires_confirmation: bool = False) -> int:
        """Save a task for tracking"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO tasks (task_type, description, requires_confirmation) VALUES (?, ?, ?)",
                (task_type, description, requires_confirmation)
            )
            self.connection.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            self.logger.error(f"Error saving task: {e}")
            return -1
    
    def update_task_status(self, task_id: int, status: str, result: Optional[str] = None):
        """Update task status"""
        try:
            cursor = self.connection.cursor()
            if status == 'completed':
                cursor.execute(
                    "UPDATE tasks SET status = ?, completed_at = CURRENT_TIMESTAMP, result = ? WHERE id = ?",
                    (status, result, task_id)
                )
            else:
                cursor.execute(
                    "UPDATE tasks SET status = ?, result = ? WHERE id = ?",
                    (status, result, task_id)
                )
            self.connection.commit()
        except sqlite3.Error as e:
            self.logger.error(f"Error updating task: {e}")
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.logger.info("Database connection closed")