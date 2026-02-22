import re
from typing import Tuple, Dict, Any, Optional
from datetime import datetime
from tools.file_tools import FileTools
from tools.web_tools import WebTools
from tools.system_tools import SystemTools
from tools.knowledge_tools import KnowledgeTools
from persistence.memory import ConversationMemory
from utils.config import Config
from utils.logger import get_logger

class TaskRouter:
    """Routes user intents to appropriate tools and tasks"""
    
    def __init__(self, config: Config, memory: ConversationMemory):
        self.logger = get_logger()
        self.config = config
        self.memory = memory
        
        # Initialize tools
        self.file_tools = FileTools(config)
        self.web_tools = WebTools(config)
        self.system_tools = SystemTools(config)
        self.knowledge_tools = KnowledgeTools(config)
        
        # Task patterns
        self.task_patterns = {
            'create_file': [
                r'create (?:a )?(file|document|text)',
                r'make (?:a )?(file|document)',
                r'generate (?:a )?(file|document)',
                r'write (?:a )?(file|document)',
                r'save (?:this|that) to (?:a )?file'
            ],
            'create_website': [
                r'create (?:a )?landing page',
                r'build (?:a )?website',
                r'make (?:a )?web page',
                r'generate (?:a )?html',
                r'create (?:a )?web (?:site|page)'
            ],
            'create_project': [
                r'create (?:a )?project',
                r'make (?:a )?project',
                r'set up (?:a )?project',
                r'new project',
                r'create (?:a )?directory'
            ],
            'browse_web': [
                r'open (?:chrome|browser)',
                r'search (?:for|the web)',
                r'google ',
                r'browse ',
                r'navigate to',
                r'go to website'
            ],
            'summarize_news': [
                r'summarize (?:the )?news',
                r'tech news',
                r'latest news',
                r'what\'s new in',
                r'news (?:about|on)'
            ],
            'check_weather': [
                r'weather (?:in|for)',
                r'temperature (?:in|for)',
                r'forecast',
                r'how cold',
                r'how hot'
            ],
            'explain_topic': [
                r'explain (?:how|what|why)',
                r'teach me (?:about)',
                r'what is',
                r'how does',
                r'tell me about',
                r'define '
            ],
            'system_action': [
                r'(?:open|launch|start) (?:application|program|app)',
                r'shutdown',
                r'restart',
                r'sleep',
                r'lock (?:computer|screen)',
                r'take screenshot'
            ],
            'remember': [
                r'remember that',
                r'remember my',
                r'save that',
                r'don\'t forget'
            ],
            'recall': [
                r'what did i (?:say|ask)',
                r'what was',
                r'remind me',
                r'do you remember'
            ]
        }
        
        # Task confirmation requirements
        self.confirmation_required = {
            'delete': True,
            'shutdown': True,
            'restart': True,
            'format': True,
            'send_message': True,
            'install': True,
            'remove': True
        }
        
        self.pending_tasks = {}
    
    def analyze_intent(self, user_input: str, context: Dict) -> Tuple[bool, str, Dict]:
        """Analyze user input to determine intent and task"""
        
        user_input_lower = user_input.lower()
        
        # Check each task pattern
        for task_type, patterns in self.task_patterns.items():
            for pattern in patterns:
                if re.search(pattern, user_input_lower):
                    # Extract parameters based on task type
                    params = self._extract_parameters(task_type, user_input, context)
                    self.logger.info(f"Task detected: {task_type} with params: {params}")
                    return True, task_type, params
        
        # No task detected
        return False, 'conversation', {}
    
    def _extract_parameters(self, task_type: str, user_input: str, context: Dict) -> Dict:
        """Extract parameters for specific task types"""
        
        params = {
            'original_input': user_input,
            'timestamp': datetime.now().isoformat(),
            'context': context
        }
        
        if task_type == 'create_file':
            params.update(self._extract_file_params(user_input))
        elif task_type == 'create_website':
            params.update(self._extract_website_params(user_input))
        elif task_type == 'create_project':
            params.update(self._extract_project_params(user_input))
        elif task_type == 'browse_web':
            params.update(self._extract_browse_params(user_input))
        elif task_type == 'summarize_news':
            params.update(self._extract_news_params(user_input))
        elif task_type == 'check_weather':
            params.update(self._extract_weather_params(user_input))
        elif task_type == 'explain_topic':
            params.update(self._extract_topic_params(user_input))
        elif task_type == 'system_action':
            params.update(self._extract_system_params(user_input))
        elif task_type == 'remember':
            params.update(self._extract_memory_params(user_input))
        elif task_type == 'recall':
            params.update(self._extract_recall_params(user_input))
        
        return params
    
    def _extract_file_params(self, text: str) -> Dict:
        """Extract file creation parameters"""
        params = {
            'filename': self._extract_filename(text),
            'content': self._extract_content(text),
            'location': self._extract_location(text)
        }
        return params
    
    def _extract_website_params(self, text: str) -> Dict:
        """Extract website creation parameters"""
        params = {
            'title': self._extract_title(text),
            'description': self._extract_description(text),
            'location': self.config.get('DESKTOP_PATH')
        }
        return params
    
    def _extract_project_params(self, text: str) -> Dict:
        """Extract project creation parameters"""
        params = {
            'name': self._extract_project_name(text),
            'type': self._extract_project_type(text),
            'location': self.config.get('PROJECTS_PATH')
        }
        return params
    
    def _extract_browse_params(self, text: str) -> Dict:
        """Extract web browsing parameters"""
        params = {
            'query': self._extract_search_query(text),
            'url': self._extract_url(text)
        }
        return params
    
    def _extract_news_params(self, text: str) -> Dict:
        """Extract news summarization parameters"""
        params = {
            'topic': self._extract_news_topic(text),
            'timeframe': self._extract_timeframe(text)
        }
        return params
    
    def _extract_weather_params(self, text: str) -> Dict:
        """Extract weather check parameters"""
        location = re.search(r'(?:in|for)\s+([a-zA-Z\s]+?)(?:\?|$|\.)', text)
        params = {
            'location': location.group(1).strip() if location else None
        }
        return params
    
    def _extract_topic_params(self, text: str) -> Dict:
        """Extract topic explanation parameters"""
        # Remove common prefixes
        topic = re.sub(r'^(explain|what is|how does|tell me about)\s+', '', text, flags=re.I)
        params = {
            'topic': topic.strip('?.,')
        }
        return params
    
    def _extract_system_params(self, text: str) -> Dict:
        """Extract system action parameters"""
        action = 'open'
        if 'shutdown' in text.lower():
            action = 'shutdown'
        elif 'restart' in text.lower():
            action = 'restart'
        elif 'sleep' in text.lower():
            action = 'sleep'
        elif 'lock' in text.lower():
            action = 'lock'
        elif 'screenshot' in text.lower():
            action = 'screenshot'
        
        params = {
            'action': action,
            'target': self._extract_application(text) if action == 'open' else None
        }
        return params
    
    def _extract_memory_params(self, text: str) -> Dict:
        """Extract memory storage parameters"""
        # Try to extract key-value pair
        parts = text.lower().split('remember that')
        if len(parts) > 1:
            memory_text = parts[1].strip()
            params = {
                'key': self._extract_memory_key(memory_text),
                'value': memory_text
            }
        else:
            params = {
                'key': 'general',
                'value': text
            }
        return params
    
    def _extract_recall_params(self, text: str) -> Dict:
        """Extract memory recall parameters"""
        params = {
            'key': self._extract_recall_key(text)
        }
        return params
    
    # Helper extraction methods
    def _extract_filename(self, text: str) -> str:
        match = re.search(r'(?:called|named)\s+[\'"]?([^\'"\s]+)', text)
        return match.group(1) if match else 'untitled.txt'
    
    def _extract_content(self, text: str) -> str:
        # This would need more sophisticated extraction
        return text
    
    def _extract_location(self, text: str) -> str:
        if 'desktop' in text.lower():
            return self.config.get('DESKTOP_PATH')
        return self.config.get('PROJECTS_PATH')
    
    def _extract_title(self, text: str) -> str:
        match = re.search(r'(?:for|about|called)\s+([^\s]+(?:\s+[^\s]+){0,5})', text)
        return match.group(1) if match else 'Web Development Company'
    
    def _extract_description(self, text: str) -> str:
        return text
    
    def _extract_project_name(self, text: str) -> str:
        match = re.search(r'(?:called|named)\s+[\'"]?([^\'"\s]+)', text)
        return match.group(1) if match else 'NewProject'
    
    def _extract_project_type(self, text: str) -> str:
        if 'python' in text.lower():
            return 'python'
        elif 'web' in text.lower():
            return 'web'
        elif 'react' in text.lower():
            return 'react'
        return 'general'
    
    def _extract_search_query(self, text: str) -> str:
        match = re.search(r'(?:search for|search|find)\s+(.+?)(?:\?|$|\.)', text, re.I)
        if match:
            return match.group(1).strip()
        match = re.search(r'open\s+(?:chrome|browser)\s+(?:and\s+)?(?:search for|go to)?\s*(.+?)(?:\?|$|\.)', text, re.I)
        if match:
            return match.group(1).strip()
        return text
    
    def _extract_url(self, text: str) -> Optional[str]:
        match = re.search(r'https?://[^\s]+', text)
        if match:
            return match.group(0)
        match = re.search(r'go to\s+([^\s]+\.[^\s]+)', text, re.I)
        if match:
            return match.group(1)
        return None
    
    def _extract_news_topic(self, text: str) -> str:
        match = re.search(r'(?:news|about|on)\s+(.+?)(?:\?|$|\.)', text, re.I)
        return match.group(1).strip() if match else 'technology'
    
    def _extract_timeframe(self, text: str) -> str:
        if 'today' in text.lower():
            return 'today'
        elif 'yesterday' in text.lower():
            return 'yesterday'
        elif 'week' in text.lower():
            return 'week'
        return 'latest'
    
    def _extract_application(self, text: str) -> str:
        match = re.search(r'(?:open|launch|start)\s+([a-zA-Z\s]+?)(?:\?|$|\.)', text, re.I)
        return match.group(1).strip() if match else None
    
    def _extract_memory_key(self, text: str) -> str:
        words = text.split()[:3]
        return '_'.join(words).lower()
    
    def _extract_recall_key(self, text: str) -> str:
        match = re.search(r'(?:remember|about|the)\s+(.+?)(?:\?|$|\.)', text, re.I)
        return match.group(1).strip() if match else 'general'
    
    def requires_confirmation(self, task_type: str, params: Dict) -> bool:
        """Check if task requires confirmation"""
        # Check for dangerous actions
        if task_type == 'system_action':
            action = params.get('action', '')
            if action in self.confirmation_required:
                return True
        
        # Check for destructive file operations
        if task_type == 'create_file' and 'delete' in task_type.lower():
            return True
        
        # Check memory for user preference
        confirmation_level = self.memory.get_preference('confirmation_level', 'normal')
        if confirmation_level == 'high':
            return True
        elif confirmation_level == 'low':
            return False
        
        return False
    
    def execute_task(self, task_type: str, params: Dict) -> Any:
        """Execute the routed task"""
        self.logger.info(f"Executing task: {task_type} with params: {params}")
        
        try:
            if task_type == 'create_file':
                return self.file_tools.create_file(params)
            elif task_type == 'create_website':
                return self.file_tools.create_website(params)
            elif task_type == 'create_project':
                return self.file_tools.create_project(params)
            elif task_type == 'browse_web':
                return self.web_tools.browse(params)
            elif task_type == 'summarize_news':
                return self.web_tools.summarize_news(params)
            elif task_type == 'check_weather':
                return self.web_tools.check_weather(params)
            elif task_type == 'explain_topic':
                return self.knowledge_tools.explain_topic(params)
            elif task_type == 'system_action':
                return self.system_tools.execute_action(params)
            elif task_type == 'remember':
                return self._handle_remember(params)
            elif task_type == 'recall':
                return self._handle_recall(params)
            else:
                return {"error": f"Unknown task type: {task_type}"}
                
        except Exception as e:
            self.logger.error(f"Task execution error: {e}")
            return {"error": str(e)}
    
    def _handle_remember(self, params: Dict) -> Dict:
        """Handle memory storage"""
        self.memory.remember_fact(params.get('key', 'general'), params.get('value', ''))
        return {"success": True, "message": "I'll remember that"}
    
    def _handle_recall(self, params: Dict) -> Dict:
        """Handle memory recall"""
        value = self.memory.recall_fact(params.get('key', 'general'))
        return {"success": True, "value": value}