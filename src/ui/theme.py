class DarkTheme:
    """Dark theme styling for JARVIS"""
    
    @staticmethod
    def get_stylesheet() -> str:
        return """
            /* Main Window */
            QMainWindow {
                background-color: #1a1e24;
            }
            
            QWidget {
                background-color: #1a1e24;
                color: #ecf0f1;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            
            /* Title Label */
            QLabel#titleLabel {
                color: #3498db;
                font-size: 24px;
                font-weight: bold;
                padding: 10px;
            }
            
            /* Status Label */
            QLabel#statusLabel {
                color: #2ecc71;
                font-size: 12px;
                padding: 5px 10px;
                background-color: #2c3e50;
                border-radius: 3px;
            }
            
            /* Input Field */
            QLineEdit {
                background-color: #2c3e50;
                border: 1px solid #3d5a73;
                border-radius: 5px;
                padding: 8px 12px;
                color: #ecf0f1;
                font-size: 14px;
                selection-background-color: #3498db;
            }
            
            QLineEdit:focus {
                border: 1px solid #3498db;
                background-color: #34495e;
            }
            
            QLineEdit:hover {
                border: 1px solid #4a6b88;
            }
            
            /* Buttons */
            QPushButton {
                background-color: #3498db;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
            
            QPushButton:hover {
                background-color: #2980b9;
            }
            
            QPushButton:pressed {
                background-color: #1f618d;
            }
            
            QPushButton:checked {
                background-color: #e74c3c;
            }
            
            QPushButton:checked:hover {
                background-color: #c0392b;
            }
            
            QPushButton:disabled {
                background-color: #7f8c8d;
                color: #bdc3c7;
            }
            
            /* Splitter */
            QSplitter::handle {
                background-color: #3d5a73;
                height: 2px;
            }
            
            QSplitter::handle:hover {
                background-color: #4a6b88;
            }
            
            /* Scrollbars */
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
            
            QScrollBar:horizontal {
                background-color: #2c3e50;
                height: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:horizontal {
                background-color: #3d5a73;
                border-radius: 6px;
                min-width: 20px;
            }
            
            QScrollBar::handle:horizontal:hover {
                background-color: #4a6b88;
            }
            
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                border: none;
                background: none;
            }
            
            /* System Tray Menu */
            QMenu {
                background-color: #2c3e50;
                border: 1px solid #3d5a73;
                color: #ecf0f1;
            }
            
            QMenu::item {
                padding: 5px 20px;
                background-color: transparent;
            }
            
            QMenu::item:selected {
                background-color: #3498db;
            }
            
            QMenu::separator {
                height: 1px;
                background-color: #3d5a73;
                margin: 5px 0px;
            }
            
            /* Tooltips */
            QToolTip {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #3d5a73;
                padding: 5px;
                border-radius: 3px;
            }
        """