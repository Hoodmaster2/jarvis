from PyQt6.QtWidgets import QWidget, QVBoxLayout, QScrollArea, QLabel, QFrame
from PyQt6.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve, QRect
from PyQt6.QtGui import QFont, QPalette, QColor
from datetime import datetime

class ChatBubble(QFrame):
    """Individual chat message bubble"""
    
    def __init__(self, sender: str, message: str, is_user: bool = False, parent=None):
        super().__init__(parent)
        self.is_user = is_user
        self.sender = sender
        self.message = message
        self.timestamp = datetime.now().strftime("%H:%M")
        
        self._setup_ui()
        self._apply_style()
    
    def _setup_ui(self):
        """Setup the bubble UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(2)
        
        # Header with sender and timestamp
        header_layout = QVBoxLayout()
        header_layout.setSpacing(0)
        
        sender_label = QLabel(f"{self.sender}")
        sender_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        sender_label.setFont(sender_font)
        
        timestamp_label = QLabel(self.timestamp)
        timestamp_font = QFont("Segoe UI", 8)
        timestamp_label.setFont(timestamp_font)
        timestamp_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        header_layout.addWidget(sender_label)
        header_layout.addWidget(timestamp_label)
        
        layout.addLayout(header_layout)
        
        # Message content
        message_label = QLabel(self.message)
        message_label.setWordWrap(True)
        message_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse |
            Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        message_font = QFont("Segoe UI", 11)
        message_label.setFont(message_font)
        
        layout.addWidget(message_label)
    
    def _apply_style(self):
        """Apply styling based on sender"""
        if self.is_user:
            self.setStyleSheet("""
                ChatBubble {
                    background-color: #2b5278;
                    border-radius: 10px;
                    border: 1px solid #3a6a9b;
                }
                QLabel {
                    color: #ffffff;
                    background: transparent;
                }
            """)
        else:
            self.setStyleSheet("""
                ChatBubble {
                    background-color: #2c3e50;
                    border-radius: 10px;
                    border: 1px solid #3d5a73;
                }
                QLabel {
                    color: #ecf0f1;
                    background: transparent;
                }
            """)
        
        # Set maximum width for bubbles (70% of parent)
        self.setMaximumWidth(700)

class ChatWidget(QWidget):
    """Main chat interface widget"""
    
    message_sent = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.messages = []
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the chat widget UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Scroll area for messages
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Container for messages
        self.message_container = QWidget()
        self.message_layout = QVBoxLayout(self.message_container)
        self.message_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.message_layout.setSpacing(10)
        self.message_layout.setContentsMargins(10, 10, 10, 10)
        
        self.scroll_area.setWidget(self.message_container)
        
        layout.addWidget(self.scroll_area)
        
        # Apply styles
        self.setStyleSheet("""
            ChatWidget {
                background-color: #1e272e;
                border: 1px solid #3d5a73;
                border-radius: 5px;
            }
            QScrollArea {
                background-color: #1e272e;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #2c3e50;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #3d5a73;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #4a6b88;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
    
    def add_message(self, sender: str, message: str, is_user: bool = False):
        """Add a new message to the chat"""
        bubble = ChatBubble(sender, message, is_user)
        
        # Add to layout
        self.message_layout.addWidget(bubble)
        self.messages.append(bubble)
        
        # Animate new message
        self._animate_new_message(bubble)
        
        # Scroll to bottom
        self.scroll_to_bottom()
    
    def _animate_new_message(self, bubble: ChatBubble):
        """Animate appearance of new message"""
        animation = QPropertyAnimation(bubble, b"geometry")
        animation.setDuration(300)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        start_rect = QRect(bubble.geometry())
        end_rect = QRect(bubble.geometry())
        
        start_rect.setHeight(0)
        bubble.setGeometry(start_rect)
        
        animation.setStartValue(start_rect)
        animation.setEndValue(end_rect)
        
        animation.start()
    
    def scroll_to_bottom(self):
        """Scroll to the bottom of the chat"""
        scrollbar = self.scroll_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def clear_chat(self):
        """Clear all messages"""
        for bubble in self.messages:
            bubble.deleteLater()
        self.messages.clear()