import threading
import queue
import sounddevice as sd
import numpy as np
import whisper
from PyQt6.QtCore import QThread, pyqtSignal
from utils.logger import get_logger
import time

class WakeListener(QThread):
    """Background thread for wake word detection"""
    
    wake_word_detected = pyqtSignal()
    listening_started = pyqtSignal()
    listening_stopped = pyqtSignal()
    
    def __init__(self, wake_word: str = "hey jarvis"):
        super().__init__()
        self.logger = get_logger()
        self.wake_word = wake_word.lower()
        self.is_running = False
        self.is_listening = False
        self.audio_queue = queue.Queue()
        
        # Load Whisper model (tiny for speed)
        self.model = whisper.load_model("tiny")
        
        # Audio settings
        self.sample_rate = 16000
        self.block_duration = 2  # seconds
        self.silence_threshold = 0.01
        
    def run(self):
        """Main listener loop"""
        self.is_running = True
        
        def audio_callback(indata, frames, time, status):
            """Callback for audio stream"""
            if status:
                self.logger.warning(f"Audio callback status: {status}")
            self.audio_queue.put(indata.copy())
        
        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                callback=audio_callback,
                blocksize=int(self.sample_rate * self.block_duration)
            ):
                self.logger.info("Wake word listener started")
                
                while self.is_running:
                    if not self.is_listening:
                        # Process audio for wake word
                        audio_data = self._get_audio_block()
                        if audio_data is not None and self._has_audio(audio_data):
                            self._check_wake_word(audio_data)
                    else:
                        # Just keep the stream alive while listening
                        time.sleep(0.1)
                        
        except Exception as e:
            self.logger.error(f"Error in wake listener: {e}")
    
    def _get_audio_block(self) -> np.ndarray:
        """Get next block of audio data"""
        blocks = []
        try:
            # Collect enough data for 2 seconds
            for _ in range(2):
                block = self.audio_queue.get(timeout=1)
                blocks.append(block)
            
            if blocks:
                return np.concatenate(blocks)
        except queue.Empty:
            pass
        return None
    
    def _has_audio(self, audio_data: np.ndarray) -> bool:
        """Check if audio block contains actual sound"""
        return np.abs(audio_data).mean() > self.silence_threshold
    
    def _check_wake_word(self, audio_data: np.ndarray):
        """Check if audio contains wake word"""
        try:
            # Convert to float32 and normalize
            audio_float = audio_data.astype(np.float32).flatten()
            
            # Transcribe with Whisper
            result = self.model.transcribe(
                audio_float,
                language='en',
                task='transcribe',
                fp16=False
            )
            
            text = result['text'].lower().strip()
            
            if self.wake_word in text:
                self.logger.info(f"Wake word detected in: '{text}'")
                self.wake_word_detected.emit()
                
        except Exception as e:
            self.logger.error(f"Error checking wake word: {e}")
    
    def start_listening(self):
        """Start active listening mode"""
        self.is_listening = True
        self.listening_started.emit()
        self.logger.info("Active listening started")
    
    def stop_listening(self):
        """Stop active listening mode"""
        self.is_listening = False
        self.listening_stopped.emit()
        self.logger.info("Active listening stopped")
    
    def stop(self):
        """Stop the wake listener thread"""
        self.is_running = False
        self.wait()
        self.logger.info("Wake listener stopped")