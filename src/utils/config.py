import os
from dotenv import load_dotenv
import json
from pathlib import Path

class Config:
    """Configuration manager for JARVIS"""
    
    def __init__(self):
        load_dotenv()
        self.config = {}
        self.load_config()
    
    def load_config(self):
        """Load configuration from environment and config file"""
        # Core settings
        self.config['GEMINI_API_KEY'] = os.getenv('GEMINI_API_KEY', '')
        self.config['WAKE_WORD'] = os.getenv('WAKE_WORD', 'hey jarvis').lower()
        
        # TTS settings
        self.config['TTS_VOICE_RATE'] = int(os.getenv('TTS_VOICE_RATE', 180))
        self.config['TTS_VOICE_VOLUME'] = float(os.getenv('TTS_VOICE_VOLUME', 0.9))
        
        # Paths
        self.config['DESKTOP_PATH'] = os.path.expanduser(os.getenv('DESKTOP_PATH', '~/Desktop'))
        self.config['PROJECTS_PATH'] = os.path.expanduser(os.getenv('PROJECTS_PATH', '~/Desktop/JARVIS_Projects'))
        self.config['MEMORY_DB_PATH'] = os.path.expanduser(os.getenv('MEMORY_DB_PATH', '~/jarvis_memory.db'))
        
        # API Keys
        self.config['OPENWEATHER_API_KEY'] = os.getenv('OPENWEATHER_API_KEY', '')
        
        # Behavior settings
        self.config['CONFIRMATION_TIMEOUT'] = int(os.getenv('CONFIRMATION_TIMEOUT', 30))
        
        # Create necessary directories
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create required directories if they don't exist"""
        Path(self.config['PROJECTS_PATH']).mkdir(parents=True, exist_ok=True)
        
    def get(self, key, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """Set configuration value (runtime only)"""
        self.config[key] = value
    
    def save_user_preference(self, key, value):
        """Save user preference to persistent storage"""
        # This would typically save to a preferences file
        pref_file = Path.home() / '.jarvis_preferences.json'
        prefs = {}
        if pref_file.exists():
            with open(pref_file, 'r') as f:
                prefs = json.load(f)
        
        prefs[key] = value
        
        with open(pref_file, 'w') as f:
            json.dump(prefs, f, indent=2)
    
    def load_user_preference(self, key, default=None):
        """Load user preference from persistent storage"""
        pref_file = Path.home() / '.jarvis_preferences.json'
        if pref_file.exists():
            with open(pref_file, 'r') as f:
                prefs = json.load(f)
                return prefs.get(key, default)
        return default