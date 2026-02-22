#!/usr/bin/env python3
"""
JARVIS AI Desktop Assistant
Main application entry point
"""

import sys
import os
import signal
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QThread
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from ui.main_window import MainWindow
from assistant.wake_listener import WakeListener
from assistant.brain import JarvisBrain
from persistence.memory import ConversationMemory
from utils.logger import setup_logger
from utils.config import Config

class JarvisApplication:
    """Main application controller"""
    
    def __init__(self):
        self.logger = setup_logger()
        self.config = Config()
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("JARVIS AI Assistant")
        self.app.setOrganizationName("JARVIS")
        
        # Set application style
        self.app.setStyle('Fusion')
        
        # Initialize components
        self.memory = ConversationMemory()
        self.brain = JarvisBrain(self.memory, self.config)
        self.wake_listener = WakeListener(self.config.get('WAKE_WORD', 'hey jarvis'))
        
        # Setup UI
        self.main_window = MainWindow(self.brain, self.memory)
        
        # Connect signals
        self.wake_listener.wake_word_detected.connect(self.on_wake_word)
        self.brain.response_ready.connect(self.main_window.display_response)
        self.brain.tts_ready.connect(self.main_window.speak_response)
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
    def run(self):
        """Start the application"""
        self.logger.info("Starting JARVIS AI Assistant")
        self.main_window.show()
        
        # Start wake word listener in background thread
        self.wake_listener.start()
        
        # Start system tray
        self.main_window.setup_system_tray()
        
        # Execute application
        exit_code = self.app.exec()
        self.cleanup()
        sys.exit(exit_code)
    
    def on_wake_word(self):
        """Handle wake word detection"""
        self.logger.info("Wake word detected")
        self.main_window.activate_from_wake()
        self.main_window.start_listening()
    
    def signal_handler(self, sig, frame):
        """Handle shutdown signals"""
        self.logger.info("Shutdown signal received")
        self.cleanup()
        sys.exit(0)
    
    def cleanup(self):
        """Clean up resources"""
        self.logger.info("Cleaning up resources")
        self.wake_listener.stop()
        self.memory.close()
        self.brain.cleanup()

if __name__ == "__main__":
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = JarvisApplication()
    app.run()