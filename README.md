# JARVIS AI Desktop Assistant

A conversational AI desktop assistant inspired by Tony Stark's JARVIS. Built with Python and modern AI technologies.

## Features

- 🎯 **Wake Word Detection**: Activates with "Hey Jarvis"
- 🎤 **Voice & Text Input**: Natural conversation via voice or typing
- 🧠 **Gemini AI Brain**: Powered by Google's Gemini API
- 💬 **Conversational Memory**: Remembers context and preferences
- 📚 **Educational**: Explains complex topics simply
- 🌐 **Web Integration**: Browsing, news summaries, weather
- 📁 **File Operations**: Creates files and projects
- 🎨 **Dark Futuristic UI**: Sleek PyQt6 interface
- 🔒 **Safe Operations**: Confirmation for dangerous actions

## Technology Stack

- **Language**: Python 3.10+
- **UI Framework**: PyQt6
- **Speech Recognition**: OpenAI Whisper
- **Text-to-Speech**: pyttsx3
- **AI Engine**: Google Gemini API
- **Database**: SQLite
- **Web Automation**: Playwright

## Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/jarvis-assistant.git
cd jarvis-assistant
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install Playwright browsers**
```bash
playwright install chromium
```

5. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys
```

6. **Run JARVIS**
```bash
python src/main.py
```

## Configuration

Edit `.env` file to configure:
- `GEMINI_API_KEY`: Your Google Gemini API key
- `OPENWEATHER_API_KEY`: OpenWeatherMap API key (optional)
- `WAKE_WORD`: Custom wake word (default: "hey jarvis")
- `TTS_VOICE_RATE`: Speech speed (default: 180)
- `TTS_VOICE_VOLUME`: Speech volume (0.0-1.0)

## Usage

### Voice Commands
- Say "Hey Jarvis" to activate
- Speak naturally after activation
- Click the microphone button for manual voice input

### Text Commands
Type your requests naturally:
- "Create a landing page for my business on the desktop"
- "Explain quantum computing in simple terms"
- "What's the weather in Tokyo?"
- "Summarize today's tech news"
- "Open Chrome and search for AI tools"

### File Operations
- Creates projects in `~/Desktop/JARVIS_Projects/`
- Screenshots saved to `~/Pictures/JARVIS_Screenshots/`
- Website projects with HTML, CSS, and JavaScript

## Architecture

```
src/
├── main.py                 # Application entry point
├── assistant/
│   ├── brain.py            # AI processing core
│   ├── conversation.py     # Dialogue management
│   ├── task_router.py      # Intent routing
│   └── wake_listener.py    # Wake word detection
├── tools/
│   ├── file_tools.py       # File operations
│   ├── web_tools.py        # Web browsing
│   ├── system_tools.py     # System control
│   ├── knowledge_tools.py  # Information retrieval
│   └── tts_tools.py        # Text-to-speech
├── ui/
│   ├── main_window.py      # Main interface
│   ├── chat_widget.py      # Chat display
│   ├── voice_waveform.py   # Audio visualization
│   └── theme.py            # Dark theme styling
└── persistence/
    ├── memory.py           # Conversation memory
    └── database.py         # SQLite storage
```

## Safety Features

- **Confirmation Required**: For shutdown, delete, restart
- **Task Tracking**: All operations logged
- **Safe File Operations**: Creates backups when needed
- **Permission System**: User must confirm dangerous actions

## Contributing

Contributions are welcome! Please read the contributing guidelines before submitting pull requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Inspired by Tony Stark's JARVIS from Marvel
- Built with Google's Gemini AI
- Uses OpenAI's Whisper for speech recognition
- PyQt6 for the beautiful interface