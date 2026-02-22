from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRectF
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QPen
import math
import random

class VoiceWaveform(QWidget):
    """Animated waveform visualization for voice input"""
    
    level_changed = pyqtSignal(float)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(60)
        self.setMaximumHeight(120)
        
        self.amplitude = 0.0
        self.target_amplitude = 0.0
        self.is_animating = False
        self.bars = 50
        self.bar_width = 4
        self.bar_spacing = 2
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.setInterval(50)  # 20 FPS
        
        # Smoothed values for animation
        self.smoothed_values = [0.0] * self.bars
        
        self.setStyleSheet("background-color: #1e272e; border-radius: 5px;")
    
    def start_animation(self):
        """Start waveform animation"""
        self.is_animating = True
        self.animation_timer.start()
    
    def stop_animation(self):
        """Stop waveform animation"""
        self.is_animating = False
        self.amplitude = 0.0
        self.target_amplitude = 0.0
        self.smoothed_values = [0.0] * self.bars
        self.animation_timer.stop()
        self.update()
    
    def update_level(self, level: float):
        """Update the current audio level (0.0 to 1.0)"""
        # Apply some smoothing and scaling
        self.target_amplitude = min(1.0, level * 3)  # Amplify quiet sounds
    
    def update_animation(self):
        """Update animation frame"""
        if self.is_animating:
            # Smoothly interpolate current amplitude
            self.amplitude += (self.target_amplitude - self.amplitude) * 0.3
            
            # Generate random variations for visual effect
            for i in range(self.bars):
                # Create smooth wave-like motion
                target = self.amplitude * (0.5 + 0.5 * math.sin(i * 0.3 + random.random()))
                self.smoothed_values[i] += (target - self.smoothed_values[i]) * 0.2
            
            self.update()
    
    def paintEvent(self, event):
        """Custom paint event for waveform"""
        if not self.is_animating and max(self.smoothed_values) < 0.01:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        # Calculate bar dimensions
        total_bar_width = self.bar_width + self.bar_spacing
        start_x = (width - (self.bars * total_bar_width)) / 2
        
        # Create gradient
        gradient = QLinearGradient(0, 0, width, 0)
        gradient.setColorAt(0, QColor(52, 152, 219))  # Light blue
        gradient.setColorAt(0.5, QColor(155, 89, 182))  # Purple
        gradient.setColorAt(1, QColor(52, 152, 219))  # Light blue
        
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Draw bars
        for i in range(self.bars):
            # Calculate bar height based on smoothed value
            bar_height = self.smoothed_values[i] * (height * 0.8)
            
            if bar_height < 2:
                continue
            
            x = start_x + i * total_bar_width
            y = (height - bar_height) / 2
            
            # Set brush with gradient
            painter.setBrush(gradient)
            
            # Draw rounded rectangle
            painter.drawRoundedRect(
                QRectF(x, y, self.bar_width, bar_height),
                2, 2
            )
    
    def resizeEvent(self, event):
        """Handle resize events"""
        super().resizeEvent(event)
        self.update()