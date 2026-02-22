import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import deque
from .database import Database
from utils.config import Config
from utils.logger import get_logger

class ConversationMemory:
    """Manages conversational context and memory for JARVIS"""
    
    def __init__(self):
        self.logger = get_logger()
        self.config = Config()
        self.db = Database(self.config.get('MEMORY_DB_PATH'))
        self.session_id = str(uuid.uuid4())
        self.short_term_memory = deque(maxlen=20)  # Last 20 exchanges
        self.context_window = []
        self.user_preferences = {}
        
        # Load saved preferences
        self._load_preferences()
        self.logger.info(f"Conversation memory initialized with session ID: {self.session_id}")
    
    def _load_preferences(self):
        """Load user preferences from database"""
        try:
            self.user_preferences = {
                'user_name': self.db.get_preference('user_name', 'User'),
                'tts_enabled': self.db.get_preference('tts_enabled', True),
                'voice_speed': self.db.get_preference('voice_speed', 180),
                'confirmation_level': self.db.get_preference('confirmation_level', 'normal'),
                'theme': self.db.get_preference('theme', 'dark')
            }
        except Exception as e:
            self.logger.error(f"Error loading preferences: {e}")
    
    def add_exchange(self, user_input: str, assistant_response: str, context: Optional[Dict] = None):
        """Add a conversation exchange to memory"""
        timestamp = datetime.now()
        
        # Save to short-term memory
        self.short_term_memory.append({
            'user': user_input,
            'assistant': assistant_response,
            'timestamp': timestamp,
            'context': context
        })
        
        # Update context window for LLM
        self.context_window.append({
            'role': 'user',
            'content': user_input
        })
        self.context_window.append({
            'role': 'assistant',
            'content': assistant_response
        })
        
        # Keep context window at reasonable size
        if len(self.context_window) > 30:  # ~15 exchanges
            self.context_window = self.context_window[-30:]
        
        # Save to database
        self.db.save_conversation(self.session_id, 'user', user_input, context)
        self.db.save_conversation(self.session_id, 'assistant', assistant_response, context)
    
    def get_recent_context(self, limit: int = 10) -> List[Dict]:
        """Get recent conversation context for LLM"""
        conversations = self.db.get_recent_conversations(self.session_id, limit)
        
        context = []
        for conv in conversations:
            context.append({
                'role': conv['role'],
                'content': conv['content']
            })
        
        # Add any additional context from short-term memory
        return context
    
    def get_conversation_summary(self) -> str:
        """Generate a summary of recent conversation"""
        recent = list(self.short_term_memory)[-5:]  # Last 5 exchanges
        
        if not recent:
            return "No recent conversation."
        
        summary = "Recent conversation:\n"
        for exchange in recent:
            summary += f"User: {exchange['user'][:100]}...\n"
            summary += f"JARVIS: {exchange['assistant'][:100]}...\n"
        
        return summary
    
    def remember_fact(self, key: str, value: Any, importance: int = 1):
        """Store a fact in long-term memory"""
        self.db.save_memory(key, value, category='fact', importance=importance)
        self.logger.debug(f"Remembered fact: {key}")
    
    def recall_fact(self, key: str) -> Optional[Any]:
        """Recall a fact from long-term memory"""
        return self.db.get_memory(key)
    
    def update_preference(self, key: str, value: Any):
        """Update user preference"""
        self.user_preferences[key] = value
        self.db.save_preference(key, value)
        self.logger.info(f"Updated preference: {key} = {value}")
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        return self.user_preferences.get(key, default)
    
    def get_session_context(self) -> Dict:
        """Get full session context for LLM"""
        return {
            'session_id': self.session_id,
            'user_name': self.get_preference('user_name', 'User'),
            'recent_context': self.get_recent_context(10),
            'preferences': self.user_preferences,
            'current_time': datetime.now().isoformat()
        }
    
    def clear_session(self):
        """Clear current session memory"""
        self.short_term_memory.clear()
        self.context_window.clear()
        self.session_id = str(uuid.uuid4())
        self.logger.info(f"Session cleared. New session ID: {self.session_id}")
    
    def close(self):
        """Close memory and database connections"""
        self.db.close()
        self.logger.info("Conversation memory closed")