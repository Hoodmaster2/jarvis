import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel,
    QSystemTrayIcon, QMenu, QApplication, QSplitter,
    QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QIcon, QAction, QFont, QColor, QPalette
from PyQt6.QtMultimedia import QAudioInput, QAudioSource, QMediaDevices
from .chat_widget import ChatWidget
from .voice_waveform import VoiceWaveform
from .theme import DarkTheme
from assistant.brain import JarvisBrain
from persistence.memory import ConversationMemory
from utils.logger import get_logger
import sounddevice as sd
import numpy as np
import whisper
import queue
import threading

class MainWindow(QMainWindow):
    """Main application window for JARVIS"""
    
    def __init__(self, brain: JarvisBrain, memory: ConversationMemory):
        super().__init__()
        self.logger = get_logger()
        self.brain = brain
        self.memory = memory
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.whisper_model = whisper.load_model("base")
        
        self._setup_ui()
        self._setup_connections()
        self._apply_theme()
        
        self.logger.info("Main window initialized")
    
    def _setup_ui(self):
        """Setup the user interface"""
        self.setWindowTitle("JARVIS AI Assistant")
        self.setMinimumSize(800, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title_label = QLabel("JARVIS")
        title_label.setObjectName("titleLabel")
        title_font = QFont("Segoe UI", 24, QFont.Weight.Bold)
        title_label.setFont(title_font)
        
        self.status_label = QLabel("Status: Idle")
        self.status_label.setObjectName("statusLabel")
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.status_label)
        
        main_layout.addLayout(header_layout)
        
        # Splitter for main content
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Chat area
        self.chat_widget = ChatWidget()
        splitter.addWidget(self.chat_widget)
        
        # Voice waveform
        self.waveform = VoiceWaveform()
        self.waveform.setMinimumHeight(100)
        splitter.addWidget(self.waveform)
        
        # Set initial sizes
        splitter.setSizes([400, 100])
        
        main_layout.addWidget(splitter)
        
        # Input area
        input_layout = QHBoxLayout()
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Type your message here...")
        self.input_field.setMinimumHeight(40)
        
        self.send_button = QPushButton("Send")
        self.send_button.setMinimumHeight(40)
        self.send_button.setMinimumWidth(80)
        
        self.voice_button = QPushButton("🎤")
        self.voice_button.setMinimumHeight(40)
        self.voice_button.setMinimumWidth(40)
        self.voice_button.setCheckable(True)
        
        input_layout.addWidget(self.input_field, 1)
        input_layout.addWidget(self.send_button)
        input_layout.addWidget(self.voice_button)
        
        main_layout.addLayout(input_layout)
        
        # Set focus policy
        self.input_field.setFocus()
    
    def _setup_connections(self):
        """Setup signal connections"""
        self.send_button.clicked.connect(self.send_message)
        self.input_field.returnPressed.connect(self.send_message)
        self.voice_button.toggled.connect(self.toggle_voice_input)
        
        # Connect brain signals
        self.brain.response_ready.connect(self.display_response)
        self.brain.tts_ready.connect(self.speak_response)
        self.brain.thinking_started.connect(self.show_thinking)
        self.brain.thinking_finished.connect(self.hide_thinking)
    
    def _apply_theme(self):
        """Apply dark theme to the application"""
        self.setStyleSheet(DarkTheme.get_stylesheet())
    
    def send_message(self):
        """Send user message to JARVIS"""
        text = self.input_field.text().strip()
        if text:
            self.chat_widget.add_message("You", text, is_user=True)
            self.input_field.clear()
            self.brain.process_input(text)
    
    def display_response(self, response: str, context: dict):
        """Display JARVIS response in chat"""
        self.chat_widget.add_message("JARVIS", response, is_user=False)
    
    def speak_response(self, text: str):
        """Speak response using TTS"""
        self.brain.tts.speak(text)
    
    def toggle_voice_input(self, checked: bool):
        """Toggle voice input mode"""
        if checked:
            self.start_listening()
        else:
            self.stop_listening()
    
    def start_listening(self):
        """Start voice input listening"""
        self.is_listening = True
        self.voice_button.setText("⏹️")
        self.status_label.setText("Status: Listening...")
        
        # Start audio capture in background thread
        self.audio_thread = threading.Thread(target=self._capture_audio)
        self.audio_thread.daemon = True
        self.audio_thread.start()
        
        # Start waveform animation
        self.waveform.start_animation()
        
        self.logger.info("Voice input started")
    
    def stop_listening(self):
        """Stop voice input listening"""
        self.is_listening = False
        self.voice_button.setChecked(False)
        self.voice_button.setText("🎤")
        self.status_label.setText("Status: Idle")
        
        # Stop waveform animation
        self.waveform.stop_animation()
        
        self.logger.info("Voice input stopped")
    
    def _capture_audio(self):
        """Capture audio from microphone"""
        def audio_callback(indata, frames, time, status):
            if status:
                self.logger.warning(f"Audio callback status: {status}")
            self.audio_queue.put(indata.copy())
        
        try:
            with sd.InputStream(
                samplerate=16000,
                channels=1,
                callback=audio_callback,
                blocksize=1600  # 0.1 second at 16kHz
            ):
                audio_data = []
                silent_chunks = 0
                
                while self.is_listening:
                    try:
                        chunk = self.audio_queue.get(timeout=0.1)
                        audio_data.append(chunk)
                        
                        # Update waveform
                        amplitude = np.abs(chunk).mean()
                        self.waveform.update_level(amplitude)
                        
                        # Check for silence to determine end of speech
                        if amplitude < 0.01:
                            silent_chunks += 1
                        else:
                            silent_chunks = 0
                        
                        # If we have enough audio and detected silence
                        if len(audio_data) > 50 and silent_chunks > 20:  # ~1 second of silence
                            break
                            
                    except queue.Empty:
                        continue
                
                if audio_data:
                    # Process the recorded audio
                    self._process_audio(audio_data)
                    
        except Exception as e:
            self.logger.error(f"Audio capture error: {e}")
    
    def _process_audio(self, audio_data):
        """Process captured audio with Whisper"""
        try:
            # Combine audio chunks
            audio = np.concatenate(audio_data)
            audio_float = audio.astype(np.float32).flatten()
            
            # Update status
            self.status_label.setText("Status: Transcribing...")
            
            # Transcribe with Whisper
            result = self.whisper_model.transcribe(
                audio_float,
                language='en',
                task='transcribe',
                fp16=False
            )
            
            text = result['text'].strip()
            
            if text:
                # Display transcribed text
                self.chat_widget.add_message("You (voice)", text, is_user=True)
                
                # Process the transcribed text
                self.brain.process_input(text)
            else:
                self.chat_widget.add_message(
                    "System",
                    "I didn't catch that. Could you please repeat?",
                    is_user=False
                )
                
        except Exception as e:
            self.logger.error(f"Transcription error: {e}")
            self.chat_widget.add_message(
                "System",
                "Sorry, I had trouble understanding the audio.",
                is_user=False
            )
        finally:
            # Stop listening mode
            self.stop_listening()
    
    def activate_from_wake(self):
        """Activate window when wake word detected"""
        self.show()
        self.raise_()
        self.activateWindow()
        self.status_label.setText("Status: Wake word detected")
        
        # Flash the window briefly
        original_opacity = self.windowOpacity()
        self.setWindowOpacity(1.0)
        QTimer.singleShot(500, lambda: self.setWindowOpacity(original_opacity))
    
    def show_thinking(self):
        """Show thinking indicator"""
        self.status_label.setText("Status: Thinking...")
    
    def hide_thinking(self):
        """Hide thinking indicator"""
        self.status_label.setText("Status: Idle")
    
    def setup_system_tray(self):
        """Setup system tray icon"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Create tray menu
        tray_menu = QMenu()
        
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        hide_action = QAction("Hide", self)
        hide_action.triggered.connect(self.hide)
        tray_menu.addAction(hide_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.quit)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        
        # Set icon (you'll need to add an icon file)
        # self.tray_icon.setIcon(QIcon("icon.png"))
        
        self.tray_icon.show()
        
        # Connect double-click to show window
        self.tray_icon.activated.connect(self.tray_icon_activated)
    
    def tray_icon_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            if self.isVisible():
                self.hide()
            else:
                self.show()
                self.raise_()
                self.activateWindow()
    
    def closeEvent(self, event):
        """Handle close event"""
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "JARVIS",
            "JARVIS is still running in the system tray.",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )