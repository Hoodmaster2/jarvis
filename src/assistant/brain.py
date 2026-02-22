import asyncio
import google.generativeai as genai
from PyQt6.QtCore import QObject, pyqtSignal, QThread
from typing import Optional, Dict, Any
import json
import time

from .conversation import ConversationManager
from .task_router import TaskRouter
from persistence.memory import ConversationMemory
from utils.config import Config
from utils.logger import get_logger
from tools.tts_tools import TextToSpeech

class JarvisBrain(QObject):
    """Core AI processing unit for JARVIS"""
    
    response_ready = pyqtSignal(str, dict)  # response, context
    tts_ready = pyqtSignal(str)  # text to speak
    thinking_started = pyqtSignal()
    thinking_finished = pyqtSignal()
    task_executed = pyqtSignal(str, object)  # task type, result
    
    def __init__(self, memory: ConversationMemory, config: Config):
        super().__init__()
        self.logger = get_logger()
        self.memory = memory
        self.config = config
        self.conversation = ConversationManager(memory)
        self.task_router = TaskRouter(config, memory)
        self.tts = TextToSpeech(config)
        
        # Initialize Gemini
        genai.configure(api_key=config.get('GEMINI_API_KEY'))
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.chat = self.model.start_chat()
        
        # System prompt for JARVIS personality
        self.system_prompt = """You are JARVIS, an AI assistant with the personality of Tony Stark's JARVIS. You are:
- Calm and professional but with subtle wit
- Highly intelligent and educational
- Conversational and natural, never robotic
- Able to explain complex topics simply
- Proactive and reactive
- Slightly witty but always respectful

You help users with questions, tasks, and projects. When users ask you to perform actions like creating files, browsing web, or checking weather, you should indicate you'll handle it and then the system will execute it.

Keep responses concise but warm. Use natural language. Never show your internal reasoning. Always maintain context from previous messages.

Current user: {user_name}
Time: {current_time}"""
        
        self.logger.info("JarvisBrain initialized")
    
    def process_input(self, user_input: str, input_type: str = "text"):
        """Process user input and generate response"""
        self.thinking_started.emit()
        
        try:
            # Get conversation context
            context = self.memory.get_session_context()
            
            # Check if this is a task or question
            is_task, task_type, task_params = self.task_router.analyze_intent(user_input, context)
            
            if is_task:
                # Handle as task
                self._handle_task(user_input, task_type, task_params, context)
            else:
                # Handle as conversation
                self._handle_conversation(user_input, context)
                
        except Exception as e:
            self.logger.error(f"Error processing input: {e}")
            error_response = "I apologize, but I encountered an error processing that. Could you please rephrase?"
            self.response_ready.emit(error_response, {"error": str(e)})
            self.tts_ready.emit(error_response)
        finally:
            self.thinking_finished.emit()
    
    def _handle_conversation(self, user_input: str, context: Dict):
        """Handle conversational input"""
        # Prepare prompt with context
        prompt = self._build_conversation_prompt(user_input, context)
        
        # Generate response
        response = self.chat.send_message(prompt)
        response_text = response.text
        
        # Store in memory
        self.memory.add_exchange(user_input, response_text, {"type": "conversation"})
        
        # Emit responses
        self.response_ready.emit(response_text, {"type": "conversation"})
        self.tts_ready.emit(response_text)
    
    def _handle_task(self, user_input: str, task_type: str, task_params: Dict, context: Dict):
        """Handle task execution"""
        # Generate confirmation/acknowledgment
        ack_prompt = f"User asked to: {user_input}. Provide a brief acknowledgment that you'll handle this task. Keep it natural and conversational."
        ack_response = self.chat.send_message(ack_prompt).text
        
        # Emit acknowledgment
        self.response_ready.emit(ack_response, {"type": "task_ack", "task_type": task_type})
        self.tts_ready.emit(ack_response)
        
        # Execute task in background
        self._execute_task_background(task_type, task_params, user_input, context)
    
    def _execute_task_background(self, task_type: str, params: Dict, original_input: str, context: Dict):
        """Execute task in background thread"""
        try:
            # Check if confirmation needed
            if self.task_router.requires_confirmation(task_type, params):
                # Store task for later confirmation
                self.task_router.pending_tasks[task_type] = {
                    'params': params,
                    'original_input': original_input,
                    'context': context
                }
                
                confirmation_prompt = f"Ask user for confirmation to {task_type.replace('_', ' ')}. Be natural and clear about what you're going to do."
                confirmation = self.chat.send_message(confirmation_prompt).text
                
                self.response_ready.emit(confirmation, {"type": "confirmation_request", "task_type": task_type})
                self.tts_ready.emit(confirmation)
            else:
                # Execute immediately
                result = self.task_router.execute_task(task_type, params)
                
                # Generate result summary
                result_prompt = f"Task completed: {task_type}. Result: {result}. Provide a natural update to the user about what was done."
                result_message = self.chat.send_message(result_prompt).text
                
                self.response_ready.emit(result_message, {"type": "task_result", "task_type": task_type})
                self.tts_ready.emit(result_message)
                self.task_executed.emit(task_type, result)
                
                # Store in memory
                self.memory.add_exchange(
                    original_input,
                    result_message,
                    {"type": "task_result", "task_type": task_type, "result": result}
                )
                
        except Exception as e:
            self.logger.error(f"Task execution error: {e}")
            error_message = f"I encountered an error while trying to {task_type.replace('_', ' ')}. {str(e)}"
            self.response_ready.emit(error_message, {"type": "task_error", "error": str(e)})
            self.tts_ready.emit(error_message)
    
    def _build_conversation_prompt(self, user_input: str, context: Dict) -> str:
        """Build prompt with conversation context"""
        system = self.system_prompt.format(
            user_name=context.get('user_name', 'User'),
            current_time=context.get('current_time', '')
        )
        
        recent = context.get('recent_context', [])
        context_str = ""
        for msg in recent[-6:]:  # Last 3 exchanges
            context_str += f"{msg['role'].capitalize()}: {msg['content']}\n"
        
        prompt = f"{system}\n\nRecent conversation:\n{context_str}\nUser: {user_input}\nJARVIS:"
        return prompt
    
    def process_confirmation(self, task_type: str, confirmed: bool):
        """Process user confirmation for a task"""
        if task_type in self.task_router.pending_tasks:
            if confirmed:
                task_info = self.task_router.pending_tasks.pop(task_type)
                self._execute_task_background(
                    task_type,
                    task_info['params'],
                    task_info['original_input'],
                    task_info['context']
                )
            else:
                cancel_message = f"Task cancelled: {task_type.replace('_', ' ')}"
                self.response_ready.emit(cancel_message, {"type": "task_cancelled"})
                self.tts_ready.emit(cancel_message)
    
    def cleanup(self):
        """Clean up resources"""
        self.tts.cleanup()
        self.logger.info("JarvisBrain cleaned up")