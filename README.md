# YouTube AI Research Assistant — Multilingual Telegram Summarizer & Contextual Q&A Bot

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![OpenClaw](https://img.shields.io/badge/LLM-OpenClaw-orange.svg)](https://github.com/openclaw)

## Overview

EYWA is an intelligent research assistant designed to transform how you consume and interact with YouTube content. Built with production-grade architecture, this system provides structured video summaries, contextual question answering, and multilingual support across five languages. The platform operates through dual interfaces: a feature-rich Telegram bot and a modern web application.

The system employs OpenClaw LLM to deliver accurate, grounded responses without hallucinations, ensuring all answers derive strictly from actual video transcripts. Whether you're conducting research, learning new topics, or organizing video content, EYWA provides the tools you need for efficient knowledge extraction.

---

## Key Features

### Dual Interface Access
- **Telegram Bot**: Full-featured conversational interface with 12+ specialized commands
- **Web Application**: Modern, responsive interface with intuitive design

### Content Processing Capabilities
- **Multiple Summary Formats**
  - Quick Summary: Concise 3-4 sentence overview
  - Standard Summary: Balanced analysis with key points
  - Detailed Analysis: Comprehensive breakdown with context
  - Bullet Points: Scannable, organized format for quick review
- **Context-Aware Q&A**: Question answering strictly grounded in video transcripts
- **Key Moments Extraction**: Automated identification of important segments with clickable timestamps
- **Quiz Generation**: Educational assessment tools with three difficulty levels (easy, medium, hard)
- **Video Statistics**: Comprehensive metrics including word count, duration, and estimated reading time
- **Multilingual Support**: Full functionality in English, Hindi, Telugu, Kannada, and Tamil
- **Bookmarks System**: Organized storage and retrieval for frequently referenced videos
- **History Tracking**: Complete record of past summaries and interactions
- **Zero Hallucination Policy**: All responses derived exclusively from source material
- **Session Management**: Maintains conversation context across multiple interactions
- **Smart Text Chunking**: Efficient processing of lengthy video transcripts

### User Experience
- Natural language command processing
- Real-time progress updates during processing
- Professionally formatted output
- Direct timestamp linking for quick navigation
- Secure credential management via environment variables
- Comprehensive command system with intuitive syntax

---

## System Architecture

### Design Philosophy

The system implements clean architecture principles, ensuring separation of concerns, maintainability, and scalability. Each layer has well-defined responsibilities and communicates through established interfaces.

```
┌───────────────────────────────────────────────────────────┐
│                      Telegram Interface                    │
│                    (telegram_bot.py)                       │
└─────────────────────┬─────────────────────────────────────┘
                      │
┌─────────────────────▼─────────────────────────────────────┐
│                    Handler Layer                           │
│                    (handlers.py)                           │
│  Command routing | Error handling | User interaction      │
└─────────────────────┬─────────────────────────────────────┘
                      │
┌─────────────────────▼─────────────────────────────────────┐
│                   Service Layer                            │
├────────────────────────────────────────────────────────────┤
│  TranscriptService | SummarizerService | QAService        │
│  QuizService | KeyMomentsService | TranslationService     │
└─────────────────────┬─────────────────────────────────────┘
                      │
┌─────────────────────▼─────────────────────────────────────┐
│                    Core Layer                              │
├────────────────────────────────────────────────────────────┤
│  OpenClawClient | Configuration | Session Store           │
└─────────────────────┬─────────────────────────────────────┘
                      │
┌─────────────────────▼─────────────────────────────────────┐
│                   External Services                        │
│  YouTube API | OpenClaw LLM | Telegram API                │
└────────────────────────────────────────────────────────────┘
```

### Project Structure

```
EYWA/
├── app/
│   ├── bot/
│   │   ├── __init__.py
│   │   ├── telegram_bot.py      # Main bot configuration
│   │   └── handlers.py           # Command and message handlers
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py             # Environment configuration
│   │   └── openclaw_client.py    # LLM client integration
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── transcript_service.py # YouTube transcript fetching
│   │   ├── summarizer_service.py # Summary generation
│   │   ├── qa_service.py         # Question answering
│   │   ├── quiz_service.py       # Quiz generation
│   │   ├── key_moments_service.py# Highlight extraction
│   │   ├── translation_service.py# Multilingual support
│   │   └── language_detector.py  # Language detection
│   │
│   ├── storage/
│   │   ├── __init__.py
│   │   └── session_store.py      # User session management
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── text_chunker.py       # Text processing utilities
│   │   └── validators.py         # Input validation
│   │
│   └── web/
│       ├── __init__.py
│       └── web_app.py            # FastAPI web application
│
├── main.py                       # Application entry point
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
├── README.md                     # Documentation
├── FEATURES.md                   # Detailed feature guide
└── eywa_bot.log                  # Application logs
```

---

## Getting Started

### System Requirements

- Python 3.11 or higher
- Telegram Bot Token (obtain from @BotFather on Telegram)
- OpenClaw LLM (local installation or cloud API access such as Groq)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/eywa-bot.git
cd eywa-bot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
# Copy the example configuration file
cp .env.example .env

# Edit .env with your credentials (Windows: notepad .env, Linux/Mac: nano .env)
```

Required environment variables:
```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
OPENCLAW_API_KEY=your_openclaw_api_key_here
OPENCLAW_BASE_URL=https://api.groq.com/openai/v1/chat/completions
MODEL_NAME=llama-3.3-70b-versatile
MAX_TOKENS=2048
TEMPERATURE=0.7
DEBUG=False
LOG_LEVEL=INFO
WEB_HOST=0.0.0.0
WEB_PORT=8000
```

4. **Start the application**

```bash
python main.py
```

Select your preferred operating mode:
- Option 1: Telegram Bot only
- Option 2: Web Interface only
- Option 3: Both interfaces simultaneously

5. **Access the Web Interface** (if Option 2 or 3 selected)

Navigate to http://localhost:8000 in your web browser

For comprehensive web interface documentation, refer to [WEB_INTERFACE.md](WEB_INTERFACE.md)

---

## Usage Guide

### Basic Workflow

1. **Start a conversation**
   ```
   /start
   ```

2. **Send a YouTube link**
   ```
   https://www.youtube.com/watch?v=dQw4w9WgXcQ
   ```

3. **Receive structured summary**
   ```
   Video Title
   
   Key Points:
   1. First key point
   2. Second key point
   3. Third key point
   4. Fourth key point
   5. Fifth key point
   
   Core Takeaway: Essential message
   ```

4. **Ask questions about the content**
   ```
   What does the video say about AI?
   ```

5. **Request multilingual responses**
   ```
   Summarize in Hindi
   Explain in Telugu
   ```

### Supported YouTube URL Formats

The system automatically parses all standard YouTube URL formats:

#### Standard Watch URLs
```
https://www.youtube.com/watch?v=VIDEO_ID
https://youtube.com/watch?v=VIDEO_ID
http://www.youtube.com/watch?v=VIDEO_ID
```

#### Short URLs
```
https://youtu.be/VIDEO_ID
```

#### Live Stream URLs
```
https://www.youtube.com/live/VIDEO_ID
https://www.youtube.com/live/VIDEO_ID?si=SHARE_ID
```

#### Mobile URLs
```
https://m.youtube.com/watch?v=VIDEO_ID
```

#### Embed and Legacy Formats
```
https://www.youtube.com/embed/VIDEO_ID
https://www.youtube.com/v/VIDEO_ID
```

#### URLs with Parameters
All formats work with additional parameters:
```
https://www.youtube.com/watch?v=VIDEO_ID&t=30s      (timestamp)
https://www.youtube.com/watch?v=VIDEO_ID&si=abc123  (share ID)
https://youtu.be/VIDEO_ID?si=xyz789                 (short URL with params)
```

The system automatically handles URL parsing and video ID extraction for all formats.

### Available Commands

#### Essential Commands
| Command | Description |
|---------|-------------|
| `/start` | Welcome message and feature overview |
| `/help` | Comprehensive command reference |
| `/clear` | Clear current video context and start fresh |

#### Summary and Analysis
| Command | Description |
|---------|-------------|
| `/formats` | View all summary format options |
| `/moments` | Extract key highlights with clickable timestamps |
| `/stats` | Get video statistics (word count, duration, reading time) |
| `/quiz [difficulty]` | Generate quiz questions (easy, medium, hard) |

#### Organization
| Command | Description |
|---------|-------------|
| `/bookmark` | Save current video to bookmarks |
| `/bookmarks` | View all bookmarked videos |
| `/unbookmark` | Remove current video from bookmarks |
| `/history` | View your summary history (last 10) |

#### Languages and Settings
| Command | Description |
|---------|-------------|
| `/language` | View and change language preferences |

### Natural Language Commands

The system understands conversational requests:

#### Summary Formats
```
"quick summary" or "tldr"      → Fast 3-sentence overview
"detailed summary"             → Comprehensive analysis
"bullet summary"               → Clean bullet points
```

#### Analysis Features
```
"show answers"                 → Reveal quiz answers
[Any question about video]     → Get context-based answer
```

### Language Specification

Specify language in multiple ways:

```
"Summarize in Hindi"
"Explain in Telugu"
"Tell me in Tamil"
"Answer in Kannada"
```

Or set a default preference using `/language`

### Example Workflows

#### Workflow 1: Quick Overview
```
1. Send YouTube link
2. Type "quick summary"
3. Ask specific questions
4. Type /bookmark to save
```

#### Workflow 2: Deep Dive
```
1. Send YouTube link
2. Type "detailed summary"
3. Type /moments to find highlights
4. Type /quiz medium to test understanding
5. Type /stats to see video metrics
```

#### Workflow 3: Learning and Testing
```
1. Send educational video link
2. Read standard summary
3. Type /quiz hard
4. Answer questions mentally
5. Type "show answers" to check responses
```

---

## Technical Implementation

### Summary Generation

The summarizer employs structured prompts to generate consistent output:
- **Title**: Concise video title (maximum 10 words)
- **Key Points**: Five main takeaways from the content
- **Timestamps**: Important moments when available
- **Core Takeaway**: Essential message (1-2 sentences)

### Question Answering System

The Q&A service implements a multi-stage process:
1. **Context Retrieval**: Identifies relevant transcript segments
2. **Grounded Answering**: Constructs responses using only transcript content
3. **Fallback Detection**: Returns "not covered" when information is absent
4. **No Hallucinations**: Strict adherence to source material

### Session Management

Each user session stores:
- Current video transcript
- Text chunks for Q&A processing
- Language preference
- Conversation history
- Last generated summary
- Quiz history
- Key moments
- Bookmarks list

Sessions are maintained in-memory with straightforward upgrade path to Redis.

### Error Handling

The system implements comprehensive error handling for:
- Invalid or malformed YouTube URLs
- Unavailable or disabled video transcripts
- LLM service connection failures
- Network communication timeouts
- Unrecognized user commands

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token | Required |
| `OPENCLAW_API_KEY` | OpenClaw API key (if needed) | Optional |
| `OPENCLAW_BASE_URL` | OpenClaw service URL | `http://localhost:11434/api/generate` |
| `MODEL_NAME` | LLM model name | `openclaw` |
| `MAX_TOKENS` | Maximum tokens for generation | `2048` |
| `TEMPERATURE` | Generation temperature (0-1) | `0.7` |
| `DEBUG` | Enable debug mode | `False` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `WEB_HOST` | Web server host address | `0.0.0.0` |
| `WEB_PORT` | Web server port | `8000` |

### OpenClaw Setup

**Local Installation:**
```bash
# Install OpenClaw
curl -fsSL https://openclaw.ai/install.sh | sh

# Pull a model
openclaw pull llama2

# Update .env
OPENCLAW_BASE_URL=http://localhost:11434/api/generate
MODEL_NAME=llama2
```

**Cloud API Access (Groq):**
```env
OPENCLAW_BASE_URL=https://api.groq.com/openai/v1/chat/completions
OPENCLAW_API_KEY=your_api_key_here
MODEL_NAME=llama-3.3-70b-versatile
```

---

## Testing

### Component Testing

Run the comprehensive test suite:
```bash
python test_bot.py
```

This validates:
- Configuration loading
- LLM connection
- LLM generation capabilities
- URL validation
- Transcript service

### URL Format Testing

Verify all YouTube URL formats:
```bash
python test_url_formats.py
```

### Manual Testing Examples

**Test YouTube transcript fetching:**
```python
python -c "
from app.services.transcript_service import get_transcript_service
import asyncio

async def test():
    service = get_transcript_service()
    transcript = await service.fetch_transcript('https://youtube.com/watch?v=dQw4w9WgXcQ')
    print(f'Fetched {len(transcript.segments)} segments')

asyncio.run(test())
"
```

**Test OpenClaw connection:**
```python
python -c "
from app.core.openclaw_client import get_openclaw_client
import asyncio

async def test():
    client = get_openclaw_client()
    is_healthy = await client.check_health()
    print(f'OpenClaw healthy: {is_healthy}')

asyncio.run(test())
"
```

---

## Design Decisions and Tradeoffs

### Architecture Choices

**Clean Architecture Implementation**
- Rationale: Ensures maintainability, testability, and scalability
- Tradeoff: Additional structural complexity versus monolithic simplicity

**Service Layer Pattern**
- Rationale: Provides separation of concerns and promotes code reusability
- Tradeoff: Increased abstraction layers versus direct implementation

**In-Memory Session Storage**
- Rationale: Simplicity, speed, and zero external dependencies for MVP
- Tradeoff: Data persistence across restarts versus implementation simplicity
- Migration Path: Designed for straightforward upgrade to Redis

### LLM Integration

**API-Based OpenClaw Integration**
- Rationale: Model-agnostic design enables easy model substitution
- Tradeoff: Network latency considerations versus local execution speed

**Structured Prompt Engineering**
- Rationale: Ensures consistent output formatting and simplified parsing
- Tradeoff: Upfront prompt design versus model fine-tuning investment

### Multilingual Support

**Prompt-Based Language Translation**
- Rationale: Eliminates need for additional models, leverages existing LLM capabilities
- Tradeoff: Translation quality variance versus dedicated translation model accuracy

---

## Roadmap

### Phase 1: Core Enhancements
- Redis integration for persistent session storage
- Conversation export functionality in multiple formats
- Extended video metadata display (views, likes, upload date)
- Playlist summarization support
- Advanced timestamp extraction algorithms

### Phase 2: Platform Expansion
- Analytics dashboard with usage insights
- Persistent user preference storage
- Additional language support expansion
- Automatic chapter detection for long videos
- Multi-video comparative analysis

### Phase 3: Advanced Features
- Vector database integration for semantic search capabilities
- Fine-tuned models for domain-specific summarization
- Voice-based response generation
- Collaborative viewing and annotation tools
- Browser extension for seamless YouTube integration

---

## Troubleshooting

### Bot Not Responding
- Verify `TELEGRAM_BOT_TOKEN` is correctly configured in .env
- Confirm bot process is running: `ps aux | grep python` (Linux/Mac) or Task Manager (Windows)
- Check application logs: `tail -f eywa_bot.log`

### Failed to Fetch Transcript Error
- Verify the video has captions or transcripts enabled
- Confirm the video is publicly accessible
- Try testing with a different video
- Check for regional restrictions

### OpenClaw Connection Failed
- Verify OpenClaw service is running: `curl http://localhost:11434/api/generate`
- Check `OPENCLAW_BASE_URL` configuration in .env
- Review OpenClaw service logs for errors
- Confirm API key is valid (if using cloud service)

### Empty Response from OpenClaw
- Increase `MAX_TOKENS` value in .env
- Verify model is loaded: `openclaw list`
- Try using a different model
- Check network connectivity to API endpoint

---

## Dependencies

### Core Libraries
- `python-telegram-bot` - Telegram bot framework
- `youtube-transcript-api` - YouTube transcript fetching
- `fastapi` - Web framework for HTTP API
- `uvicorn` - ASGI server for FastAPI
- `aiohttp` - Asynchronous HTTP client

### Configuration and Validation
- `python-dotenv` - Environment variable management
- `pydantic` - Data validation and settings management
- `pydantic-settings` - Settings management with type validation

### Future Enhancements
- `sentence-transformers` - Text embeddings for semantic search
- `redis` - Persistent session storage

---

## Contributing

Contributions are welcome and appreciated. Please follow these guidelines:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Follow existing code style and architecture patterns
4. Add comprehensive docstrings to all functions
5. Test thoroughly before submitting
6. Submit a pull request with detailed description

### Code Standards
- Follow PEP 8 style guidelines
- Write descriptive commit messages
- Include unit tests for new features
- Update documentation as needed

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for complete details.

---

## Acknowledgments

- OpenClaw: Providing robust LLM infrastructure
- python-telegram-bot: Comprehensive Telegram bot framework
- youtube-transcript-api: Reliable transcript extraction capabilities

---

## Support

### Contact Channels

- Bug Reports and Feature Requests: [GitHub Issues](https://github.com/yourusername/eywa-bot/issues)
- Community Discussions: [GitHub Discussions](https://github.com/yourusername/eywa-bot/discussions)
- Direct Contact: your.email@example.com

### Documentation

- Main Documentation: [README.md](README.md)
- Feature Guide: [FEATURES.md](FEATURES.md)
- Web Interface Guide: [WEB_INTERFACE.md](WEB_INTERFACE.md)
- Enhancement Log: [ENHANCEMENT_SUMMARY.md](ENHANCEMENT_SUMMARY.md)

---

## Project Support

If you find this project valuable, please consider:
- Starring the repository on GitHub
- Reporting bugs and issues you encounter
- Suggesting new features and improvements
- Sharing the project with your network
- Contributing code or documentation

---

<div align="center">

**Developed by the EYWA Team**

Making YouTube content accessible, summarized, and multilingual for researchers worldwide.

[Documentation](README.md) | [Features](FEATURES.md) | [GitHub](https://github.com/yourusername/eywa-bot) | [Issues](https://github.com/yourusername/eywa-bot/issues)

</div>
