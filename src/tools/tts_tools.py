import pyttsx3
import threading
from queue import Queue
from typing import Optional
from PyQt6.QtCore import QObject, pyqtSignal
from utils.config import Config
from utils.logger import get_logger

class TextToSpeech(QObject):
    """Text-to-speech engine for JARVIS"""
    
    speaking_started = pyqtSignal()
    speaking_finished = pyqtSignal()
    
    def __init__(self, config: Config):
        super().__init__()
        self.logger = get_logger()
        self.config = config
        self.engine = None
        self.speech_queue = Queue()
        self.is_speaking = False
        self.speech_thread = None
        self._initialize_engine()
        
    def _initialize_engine(self):
        """Initialize TTS engine"""
        try:
            self.engine = pyttsx3.init()
            
            # Configure voice
            voices = self.engine.getProperty('voices')
            if voices:
                # Try to find a good voice (varies by OS)
                for voice in voices:
                    if 'english' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
            
            # Set properties
            self.engine.setProperty('rate', self.config.get('TTS_VOICE_RATE', 180))
            self.engine.setProperty('volume', self.config.get('TTS_VOICE_VOLUME', 0.9))
            
            self.logger.info("TTS engine initialized")
            
        except Exception as e:
            self.logger.error(f"Error initializing TTS: {e}")
            self.engine = None
    
    def speak(self, text: str):
        """Speak text (non-blocking)"""
        if not text or not self.engine:
            return
        
        # Add to queue
        self.speech_queue.put(text)
        
        # Start processing thread if not already running
        if not self.is_speaking:
            self.speech_thread = threading.Thread(target=self._process_queue)
            self.speech_thread.daemon = True
            self.speech_thread.start()
    
    def _process_queue(self):
        """Process speech queue in background"""
        self.is_speaking = True
        
        while not self.speech_queue.empty():
            text = self.speech_queue.get()
            
            try:
                self.speaking_started.emit()
                self.logger.debug(f"Speaking: {text[:50]}...")
                
                # Speak (this blocks)
                self.engine.say(text)
                self.engine.runAndWait()
                
                self.speaking_finished.emit()
                
            except Exception as e:
                self.logger.error(f"TTS error: {e}")
            
            self.speech_queue.task_done()
        
        self.is_speaking = False
    
    def speak_blocking(self, text: str):
        """Speak text (blocking)"""
        if not text or not self.engine:
            return
        
        try:
            self.speaking_started.emit()
            self.engine.say(text)
            self.engine.runAndWait()
            self.speaking_finished.emit()
        except Exception as e:
            self.logger.error(f"TTS error: {e}")
    
    def set_rate(self, rate: int):
        """Set speech rate"""
        if self.engine:
            self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set speech volume (0.0 to 1.0)"""
        if self.engine:
            self.engine.setProperty('volume', max(0.0, min(1.0, volume)))
    
    def stop(self):
        """Stop current speech"""
        if self.engine:
            # Clear queue
            while not self.speech_queue.empty():
                try:
                    self.speech_queue.get_nowait()
                except:
                    pass
            
            # Stop engine
            self.engine.stop()
    
    def cleanup(self):
        """Clean up TTS resources"""
        self.stop()
        if self.engine:
            self.engine.stop()
            # Note: pyttsx3 doesn't have a proper close method
            self.logger.info("TTS engine cleaned up")