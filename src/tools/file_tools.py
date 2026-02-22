import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
from utils.config import Config
from utils.logger import get_logger

class FileTools:
    """File and project management tools for JARVIS"""
    
    def __init__(self, config: Config):
        self.logger = get_logger()
        self.config = config
        self.desktop_path = Path(config.get('DESKTOP_PATH'))
        self.projects_path = Path(config.get('PROJECTS_PATH'))
        
    def create_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a file with content"""
        try:
            filename = params.get('filename', 'untitled.txt')
            content = params.get('content', '')
            location = params.get('location', self.desktop_path)
            
            # Ensure location exists
            location_path = Path(location)
            location_path.mkdir(parents=True, exist_ok=True)
            
            # Create full file path
            file_path = location_path / filename
            
            # Write content
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.logger.info(f"File created: {file_path}")
            
            return {
                'success': True,
                'path': str(file_path),
                'message': f"File created successfully at {file_path}"
            }
            
        except Exception as e:
            self.logger.error(f"Error creating file: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to create file: {str(e)}"
            }
    
    def create_website(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a website/landing page"""
        try:
            title = params.get('title', 'Web Development Company')
            description = params.get('description', 'Professional web development services')
            location = params.get('location', self.desktop_path)
            
            # Create project folder
            project_name = title.lower().replace(' ', '_')
            project_path = Path(location) / project_name
            project_path.mkdir(parents=True, exist_ok=True)
            
            # Generate HTML content
            html_content = self._generate_landing_page_html(title, description)
            css_content = self._generate_landing_page_css()
            
            # Write files
            with open(project_path / 'index.html', 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            with open(project_path / 'styles.css', 'w', encoding='utf-8') as f:
                f.write(css_content)
            
            self.logger.info(f"Website created at {project_path}")
            
            return {
                'success': True,
                'path': str(project_path),
                'message': f"Website created successfully at {project_path}"
            }
            
        except Exception as e:
            self.logger.error(f"Error creating website: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to create website: {str(e)}"
            }
    
    def create_project(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new project directory structure"""
        try:
            name = params.get('name', 'NewProject')
            project_type = params.get('type', 'general')
            location = params.get('location', self.projects_path)
            
            # Create project root
            project_path = Path(location) / name
            project_path.mkdir(parents=True, exist_ok=True)
            
            # Create subdirectories based on project type
            if project_type == 'python':
                self._create_python_project(project_path, name)
            elif project_type == 'web':
                self._create_web_project(project_path, name)
            elif project_type == 'react':
                self._create_react_project(project_path, name)
            else:
                self._create_general_project(project_path, name)
            
            self.logger.info(f"Project created: {project_path}")
            
            return {
                'success': True,
                'path': str(project_path),
                'message': f"Project '{name}' created successfully"
            }
            
        except Exception as e:
            self.logger.error(f"Error creating project: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to create project: {str(e)}"
            }
    
    def _create_python_project(self, path: Path, name: str):
        """Create Python project structure"""
        # Create directories
        (path / 'src').mkdir(exist_ok=True)
        (path / 'tests').mkdir(exist_ok=True)
        (path / 'docs').mkdir(exist_ok=True)
        
        # Create files
        with open(path / 'README.md', 'w') as f:
            f.write(f"# {name}\n\nPython project created by JARVIS\n")
        
        with open(path / 'requirements.txt', 'w') as f:
            f.write("# Add your dependencies here\n")
        
        with open(path / 'src' / '__init__.py', 'w') as f:
            f.write(f'"""\n{name} package\n"""\n')
        
        with open(path / 'src' / 'main.py', 'w') as f:
            f.write(f'''#!/usr/bin/env python3
"""
Main entry point for {name}
"""

def main():
    print("Hello from {name}!")

if __name__ == "__main__":
    main()
''')
    
    def _create_web_project(self, path: Path, name: str):
        """Create web project structure"""
        # Create directories
        (path / 'css').mkdir(exist_ok=True)
        (path / 'js').mkdir(exist_ok=True)
        (path / 'images').mkdir(exist_ok=True)
        
        # Create files
        with open(path / 'index.html', 'w') as f:
            f.write(self._generate_index_html(name))
        
        with open(path / 'css' / 'styles.css', 'w') as f:
            f.write(self._generate_landing_page_css())
        
        with open(path / 'js' / 'main.js', 'w') as f:
            f.write('// JavaScript for {name}\nconsole.log("Hello from {name}!");\n')
        
        with open(path / 'README.md', 'w') as f:
            f.write(f"# {name}\n\nWeb project created by JARVIS\n")
    
    def _create_react_project(self, path: Path, name: str):
        """Create React project structure (simplified)"""
        (path / 'src').mkdir(exist_ok=True)
        (path / 'public').mkdir(exist_ok=True)
        (path / 'src' / 'components').mkdir(exist_ok=True)
        
        with open(path / 'package.json', 'w') as f:
            f.write(f'''{{
  "name": "{name.lower()}",
  "version": "1.0.0",
  "private": true,
  "dependencies": {{
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  }}
}}''')
    
    def _create_general_project(self, path: Path, name: str):
        """Create general project structure"""
        (path / 'docs').mkdir(exist_ok=True)
        
        with open(path / 'README.md', 'w') as f:
            f.write(f"# {name}\n\nProject created by JARVIS on {datetime.now()}\n")
    
    def _generate_landing_page_html(self, title: str, description: str) -> str:
        """Generate HTML for landing page"""
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <nav>
            <div class="logo">{title}</div>
            <ul>
                <li><a href="#home">Home</a></li>
                <li><a href="#services">Services</a></li>
                <li><a href="#about">About</a></li>
                <li><a href="#contact">Contact</a></li>
            </ul>
        </nav>
    </header>

    <main>
        <section id="home" class="hero">
            <h1>{title}</h1>
            <p>{description}</p>
            <button class="cta-button">Get Started</button>
        </section>

        <section id="services">
            <h2>Our Services</h2>
            <div class="services-grid">
                <div class="service-card">
                    <h3>Web Development</h3>
                    <p>Custom websites tailored to your needs</p>
                </div>
                <div class="service-card">
                    <h3>Mobile Apps</h3>
                    <p>iOS and Android applications</p>
                </div>
                <div class="service-card">
                    <h3>Cloud Solutions</h3>
                    <p>Scalable cloud infrastructure</p>
                </div>
            </div>
        </section>
    </main>

    <footer>
        <p>&copy; {datetime.now().year} {title}. All rights reserved.</p>
    </footer>

    <script src="script.js"></script>
</body>
</html>'''
    
    def _generate_landing_page_css(self) -> str:
        """Generate CSS for landing page"""
        return '''* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.6;
    color: #333;
}

header {
    background: #2c3e50;
    color: white;
    padding: 1rem 0;
    position: fixed;
    width: 100%;
    top: 0;
    z-index: 1000;
}

nav {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 2rem;
}

.logo {
    font-size: 1.5rem;
    font-weight: bold;
}

nav ul {
    display: flex;
    list-style: none;
}

nav ul li a {
    color: white;
    text-decoration: none;
    padding: 0.5rem 1rem;
    transition: color 0.3s;
}

nav ul li a:hover {
    color: #3498db;
}

.hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    text-align: center;
    padding: 100px 2rem;
    margin-top: 60px;
}

.hero h1 {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.hero p {
    font-size: 1.2rem;
    margin-bottom: 2rem;
}

.cta-button {
    background: #3498db;
    color: white;
    border: none;
    padding: 1rem 2rem;
    font-size: 1.1rem;
    border-radius: 5px;
    cursor: pointer;
    transition: background 0.3s;
}

.cta-button:hover {
    background: #2980b9;
}

#services {
    padding: 4rem 2rem;
    max-width: 1200px;
    margin: 0 auto;
}

#services h2 {
    text-align: center;
    margin-bottom: 3rem;
    font-size: 2.5rem;
}

.services-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 2rem;
}

.service-card {
    background: #f8f9fa;
    padding: 2rem;
    border-radius: 10px;
    text-align: center;
    transition: transform 0.3s;
}

.service-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
}

.service-card h3 {
    margin-bottom: 1rem;
    color: #2c3e50;
}

footer {
    background: #2c3e50;
    color: white;
    text-align: center;
    padding: 2rem;
    margin-top: 4rem;
}

@media (max-width: 768px) {
    nav {
        flex-direction: column;
        text-align: center;
    }
    
    nav ul {
        margin-top: 1rem;
    }
    
    .hero h1 {
        font-size: 2rem;
    }
}'''
    
    def _generate_index_html(self, title: str) -> str:
        """Generate basic index.html"""
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="stylesheet" href="css/styles.css">
</head>
<body>
    <h1>Welcome to {title}</h1>
    <p>This project was created by JARVIS</p>
    <script src="js/main.js"></script>
</body>
</html>'''