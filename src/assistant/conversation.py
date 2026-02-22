import re
from typing import Dict, Any, List, Optional
from datetime import datetime
from persistence.memory import ConversationMemory
from utils.logger import get_logger

class ConversationManager:
    """Manages conversation flow and context for JARVIS"""
    
    def __init__(self, memory: ConversationMemory):
        self.logger = get_logger()
        self.memory = memory
        self.conversation_state = {
            'current_topic': None,
            'awaiting_confirmation': False,
            'pending_task': None,
            'last_interaction': None
        }
        
        # Common patterns for conversation management
        self.greeting_patterns = [
            r'^hi\b', r'^hello\b', r'^hey\b', r'^good morning',
            r'^good afternoon', r'^good evening', r'^what\'?s up'
        ]
        
        self.farewell_patterns = [
            r'^bye\b', r'^goodbye\b', r'^see you', r'^later'
        ]
        
        self.thanks_patterns = [
            r'thanks?\b', r'thank you', r'appreciate'
        ]
    
    def process_message(self, message: str) -> Dict[str, Any]:
        """Process incoming message and determine conversation state"""
        
        # Check message type
        message_lower = message.lower().strip()
        
        # Handle empty messages
        if not message_lower:
            return {
                'type': 'empty',
                'response': "I didn't catch that. Could you repeat?"
            }
        
        # Check for greetings
        if self._is_greeting(message_lower):
            return self._handle_greeting()
        
        # Check for farewells
        if self._is_farewell(message_lower):
            return self._handle_farewell()
        
        # Check for thanks
        if self._is_thanks(message_lower):
            return self._handle_thanks()
        
        # Check for confirmation responses
        if self.conversation_state['awaiting_confirmation']:
            return self._handle_confirmation(message_lower)
        
        # Check for follow-up questions
        if self._is_follow_up(message_lower):
            return {
                'type': 'follow_up',
                'context': self._get_current_context()
            }
        
        # Default to new query
        return {
            'type': 'new_query',
            'message': message,
            'context': self._get_current_context()
        }
    
    def _is_greeting(self, message: str) -> bool:
        """Check if message is a greeting"""
        return any(re.search(pattern, message) for pattern in self.greeting_patterns)
    
    def _is_farewell(self, message: str) -> bool:
        """Check if message is a farewell"""
        return any(re.search(pattern, message) for pattern in self.farewell_patterns)
    
    def _is_thanks(self, message: str) -> bool:
        """Check if message is expressing thanks"""
        return any(re.search(pattern, message) for pattern in self.thanks_patterns)
    
    def _is_follow_up(self, message: str) -> bool:
        """Check if message is a follow-up to previous conversation"""
        # Common follow-up indicators
        follow_up_indicators = [
            r'^and', r'^also', r'^what about', r'^how about',
            r'^tell me more', r'^explain that', r'^continue'
        ]
        
        # If we have recent context and message is short or has indicators
        recent = self.memory.get_recent_context(2)
        if recent and (len(message.split()) < 5 or 
                      any(re.search(pattern, message.lower()) for pattern in follow_up_indicators)):
            return True
        
        return False
    
    def _handle_greeting(self) -> Dict[str, Any]:
        """Handle greeting messages"""
        user_name = self.memory.get_preference('user_name', 'User')
        time_of_day = self._get_time_of_day()
        
        responses = [
            f"Good {time_of_day}, {user_name}. How can I assist you today?",
            f"Hello {user_name}. Ready to help with whatever you need.",
            f"Hey there, {user_name}. What's on your mind?"
        ]
        
        import random
        response = random.choice(responses)
        
        return {
            'type': 'greeting',
            'response': response,
            'context': {'greeting': True}
        }
    
    def _handle_farewell(self) -> Dict[str, Any]:
        """Handle farewell messages"""
        responses = [
            "Goodbye. I'll be here when you need me.",
            "Until next time. Take care.",
            "Signing off. Have a great day."
        ]
        
        import random
        response = random.choice(responses)
        
        return {
            'type': 'farewell',
            'response': response,
            'context': {'farewell': True}
        }
    
    def _handle_thanks(self) -> Dict[str, Any]:
        """Handle thank you messages"""
        responses = [
            "You're welcome. Happy to help.",
            "My pleasure. Anything else I can assist with?",
            "Glad I could help. Let me know if you need anything else."
        ]
        
        import random
        response = random.choice(responses)
        
        return {
            'type': 'thanks',
            'response': response,
            'context': {'thanks': True}
        }
    
    def _handle_confirmation(self, message: str) -> Dict[str, Any]:
        """Handle confirmation responses"""
        if self._is_affirmative(message):
            self.conversation_state['awaiting_confirmation'] = False
            return {
                'type': 'confirmation_yes',
                'task': self.conversation_state['pending_task'],
                'response': "Confirmed. I'll proceed with that."
            }
        elif self._is_negative(message):
            self.conversation_state['awaiting_confirmation'] = False
            self.conversation_state['pending_task'] = None
            return {
                'type': 'confirmation_no',
                'response': "Task cancelled. Let me know if you need anything else."
            }
        else:
            return {
                'type': 'confirmation_ambiguous',
                'response': "I'm not sure if you're confirming. Please say 'yes' to proceed or 'no' to cancel."
            }
    
    def _is_affirmative(self, message: str) -> bool:
        """Check if message is affirmative"""
        affirmative_patterns = [
            r'^yes\b', r'^yeah\b', r'^yep\b', r'^sure\b',
            r'^go ahead\b', r'^proceed\b', r'^confirm\b',
            r'^okay?\b', r'^ok\b'
        ]
        return any(re.search(pattern, message) for pattern in affirmative_patterns)
    
    def _is_negative(self, message: str) -> bool:
        """Check if message is negative"""
        negative_patterns = [
            r'^no\b', r'^nope\b', r'^cancel\b', r'^stop\b',
            r'^don\'?t\b', r'^abort\b'
        ]
        return any(re.search(pattern, message) for pattern in negative_patterns)
    
    def _get_time_of_day(self) -> str:
        """Get time of day for greeting"""
        hour = datetime.now().hour
        if hour < 12:
            return "morning"
        elif hour < 17:
            return "afternoon"
        else:
            return "evening"
    
    def _get_current_context(self) -> Dict[str, Any]:
        """Get current conversation context"""
        recent = self.memory.get_recent_context(5)
        
        return {
            'recent_messages': recent,
            'current_topic': self.conversation_state['current_topic'],
            'awaiting_confirmation': self.conversation_state['awaiting_confirmation']
        }
    
    def update_state(self, key: str, value: Any):
        """Update conversation state"""
        self.conversation_state[key] = value
        self.conversation_state['last_interaction'] = datetime.now()
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """Get conversation state value"""
        return self.conversation_state.get(key, default)