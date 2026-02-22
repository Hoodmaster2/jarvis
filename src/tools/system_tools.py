import os
import subprocess
import platform
import pyautogui
import psutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from utils.config import Config
from utils.logger import get_logger

class SystemTools:
    """System operations and control tools"""
    
    def __init__(self, config: Config):
        self.logger = get_logger()
        self.config = config
        self.system = platform.system()
        
    def execute_action(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute system actions"""
        action = params.get('action', '')
        
        action_map = {
            'open': self._open_application,
            'shutdown': self._shutdown_system,
            'restart': self._restart_system,
            'sleep': self._sleep_system,
            'lock': self._lock_system,
            'screenshot': self._take_screenshot
        }
        
        if action in action_map:
            return action_map[action](params)
        else:
            return {"error": f"Unknown action: {action}"}
    
    def _open_application(self, params: Dict) -> Dict[str, Any]:
        """Open an application"""
        try:
            app_name = params.get('target', '').lower()
            
            if not app_name:
                return {"error": "No application specified"}
            
            # Common application commands per OS
            if self.system == 'Windows':
                commands = {
                    'chrome': 'start chrome',
                    'browser': 'start chrome',
                    'notepad': 'notepad',
                    'calculator': 'calc',
                    'explorer': 'explorer',
                }
            elif self.system == 'Darwin':  # macOS
                commands = {
                    'chrome': 'open -a "Google Chrome"',
                    'browser': 'open -a "Google Chrome"',
                    'safari': 'open -a Safari',
                    'finder': 'open .',
                    'terminal': 'open -a Terminal',
                }
            else:  # Linux
                commands = {
                    'chrome': 'google-chrome',
                    'browser': 'firefox',
                    'firefox': 'firefox',
                    'terminal': 'gnome-terminal',
                    'files': 'nautilus',
                }
            
            # Find matching command
            cmd = None
            for key, command in commands.items():
                if key in app_name:
                    cmd = command
                    break
            
            if cmd:
                if self.system == 'Windows':
                    os.system(f'start {cmd}')
                else:
                    subprocess.Popen(cmd, shell=True)
                
                return {
                    'success': True,
                    'message': f"Opening {app_name}"
                }
            else:
                return {
                    'success': False,
                    'message': f"I don't know how to open {app_name}"
                }
                
        except Exception as e:
            self.logger.error(f"Error opening application: {e}")
            return {"error": str(e)}
    
    def _shutdown_system(self, params: Dict) -> Dict[str, Any]:
        """Shutdown the system"""
        try:
            delay = params.get('delay', 60)  # Default 60 seconds
            
            if self.system == 'Windows':
                os.system(f'shutdown /s /t {delay}')
            elif self.system == 'Darwin':
                os.system(f'sudo shutdown -h +{delay//60}')
            else:  # Linux
                os.system(f'shutdown -h +{delay//60}')
            
            return {
                'success': True,
                'message': f"System will shutdown in {delay} seconds"
            }
            
        except Exception as e:
            self.logger.error(f"Error shutting down: {e}")
            return {"error": str(e)}
    
    def _restart_system(self, params: Dict) -> Dict[str, Any]:
        """Restart the system"""
        try:
            delay = params.get('delay', 60)
            
            if self.system == 'Windows':
                os.system(f'shutdown /r /t {delay}')
            elif self.system == 'Darwin':
                os.system(f'sudo shutdown -r +{delay//60}')
            else:  # Linux
                os.system(f'shutdown -r +{delay//60}')
            
            return {
                'success': True,
                'message': f"System will restart in {delay} seconds"
            }
            
        except Exception as e:
            self.logger.error(f"Error restarting: {e}")
            return {"error": str(e)}
    
    def _sleep_system(self, params: Dict) -> Dict[str, Any]:
        """Put system to sleep"""
        try:
            if self.system == 'Windows':
                os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0')
            elif self.system == 'Darwin':
                os.system('pmset sleepnow')
            else:  # Linux
                os.system('systemctl suspend')
            
            return {
                'success': True,
                'message': "System going to sleep"
            }
            
        except Exception as e:
            self.logger.error(f"Error sleeping: {e}")
            return {"error": str(e)}
    
    def _lock_system(self, params: Dict) -> Dict[str, Any]:
        """Lock the system"""
        try:
            if self.system == 'Windows':
                os.system('rundll32.exe user32.dll,LockWorkStation')
            elif self.system == 'Darwin':
                os.system('/System/Library/CoreServices/Menu\ Extras/User.menu/Contents/Resources/CGSession -suspend')
            else:  # Linux
                os.system('gnome-screensaver-command -l')
            
            return {
                'success': True,
                'message': "System locked"
            }
            
        except Exception as e:
            self.logger.error(f"Error locking: {e}")
            return {"error": str(e)}
    
    def _take_screenshot(self, params: Dict) -> Dict[str, Any]:
        """Take a screenshot"""
        try:
            # Create screenshots directory
            screenshot_dir = Path.home() / 'Pictures' / 'JARVIS_Screenshots'
            screenshot_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = screenshot_dir / f'screenshot_{timestamp}.png'
            
            # Take screenshot
            screenshot = pyautogui.screenshot()
            screenshot.save(str(filename))
            
            return {
                'success': True,
                'path': str(filename),
                'message': f"Screenshot saved to {filename}"
            }
            
        except Exception as e:
            self.logger.error(f"Error taking screenshot: {e}")
            return {"error": str(e)}
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'success': True,
                'os': self.system,
                'cpu_usage': cpu_percent,
                'memory_total': memory.total,
                'memory_available': memory.available,
                'memory_percent': memory.percent,
                'disk_total': disk.total,
                'disk_free': disk.free,
                'disk_percent': disk.percent,
                'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting system info: {e}")
            return {"error": str(e)}