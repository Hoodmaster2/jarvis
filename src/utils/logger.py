import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

def setup_logger(name='JARVIS'):
    """Setup application logger"""
    # Create logs directory
    log_dir = Path.home() / '.jarvis_logs'
    log_dir.mkdir(exist_ok=True)
    
    # Configure logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_format)
    
    # File handler
    file_handler = RotatingFileHandler(
        log_dir / 'jarvis.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_format)
    
    # Add handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger

# Global logger instance
_logger = None

def get_logger():
    """Get or create logger instance"""
    global _logger
    if _logger is None:
        _logger = setup_logger()
    return _logger